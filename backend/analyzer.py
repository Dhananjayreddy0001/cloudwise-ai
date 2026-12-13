
import pandas as pd


def analyze_billing_csv(file):
    try:
        # Read CSV file
        df = pd.read_csv(file)

        # Normalize column names
        df.columns = [
            str(col).strip().lower()
            for col in df.columns
        ]

        # Supported service column names
        service_columns = [
            "service",
            "product_product_name",
            "line_item_product_code"
        ]

        # Supported cost column names
        cost_columns = [
            "cost",
            "amount",
            "line_item_unblended_cost",
            "line_item_blended_cost"
        ]

        # Identify service and cost columns
        service_col = next(
            (col for col in service_columns if col in df.columns),
            None
        )

        cost_col = next(
            (col for col in cost_columns if col in df.columns),
            None
        )

        # Validate required columns
        if not service_col or not cost_col:
            raise ValueError(
                "CSV must contain a service column and a cost column."
            )

        # Convert cost values into numeric format
        df[cost_col] = pd.to_numeric(
            df[cost_col],
            errors="coerce"
        )

        # Remove invalid cost records
        df = df.dropna(subset=[cost_col])

        if df.empty:
            raise ValueError("No valid billing records found.")

        # Reject negative costs for this MVP
        if (df[cost_col] < 0).any():
            raise ValueError(
                "Negative costs are not supported in this MVP."
            )

        # Handle missing service names
        df[service_col] = (
            df[service_col]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .replace("", "Unknown")
        )

        # Calculate total expenditure
        total_cost = float(df[cost_col].sum())

        # Calculate service-wise expenditure
        service_costs = (
            df.groupby(service_col)[cost_col]
            .sum()
            .sort_values(ascending=False)
        )

        # Prepare service breakdown
        breakdown = [
            {
                "service": str(service),
                "cost": round(float(cost), 2)
            }
            for service, cost in service_costs.items()
        ]

        # Identify highest-cost service
        highest_service = breakdown[0]

        # Calculate statistical anomaly threshold
        mean_cost = service_costs.mean()
        std_cost = service_costs.std()

        anomalies = []

        # Detect unusually high service costs
        for service, cost in service_costs.items():

            if std_cost > 0 and cost > mean_cost + (2 * std_cost):
                anomalies.append({
                    "service": str(service),
                    "cost": round(float(cost), 2),
                    "reason": (
                        "Service cost is unusually high "
                        "compared with other services."
                    )
                })

        # Return analysis results
        return {
            "currency": "USD",
            "total_cost": round(total_cost, 2),
            "total_records": int(len(df)),
            "service_breakdown": breakdown,
            "highest_cost_service": highest_service,
            "potential_anomalies": anomalies
        }

    except pd.errors.EmptyDataError:
        raise ValueError("The uploaded CSV is empty.")

    except pd.errors.ParserError:
        raise ValueError("Unable to parse the CSV file.")
