import pandas as pd


class VotesResults:
    """ "
    This class will be used to create a dataframe with the number of support and oppose votes for each legislator and bill.
    It will also export the dataframes to CSV files.

    Args:
        bills_file: Path to bills.csv file
        legislators_file: Path to legislators.csv file
        vote_results_file: Path to vote_results.csv file
        votes_file: Path to votes.csv file
    """

    def __init__(
        self,
        bills_file: str,
        legislators_file: str,
        vote_results_file: str,
        votes_file: str,
    ):
        try:
            self.bills = pd.read_csv(bills_file)
            self.validate_dataframes("bills", self.bills)
        except FileNotFoundError:
            raise FileNotFoundError(f"Bills file not found: {bills_file}")
        try:
            self.legislators = pd.read_csv(legislators_file)
            self.validate_dataframes("legislators", self.legislators)
        except FileNotFoundError:
            raise FileNotFoundError(f"Legislators file not found: {legislators_file}")
        try:
            self.vote_results = pd.read_csv(vote_results_file)
            self.validate_dataframes("vote_results", self.vote_results)
        except FileNotFoundError:
            raise FileNotFoundError(f"Vote results file not found: {vote_results_file}")
        try:
            self.votes = pd.read_csv(votes_file)
            self.validate_dataframes("votes", self.votes)
        except FileNotFoundError:
            raise FileNotFoundError(f"Votes file not found: {votes_file}")

    def validate_dataframes(self, dataframe_name: str, dataframe: pd.DataFrame):
        required_columns = {
            "bills": ["id", "title", "sponsor_id"],
            "legislators": ["id", "name"],
            "vote_results": ["id", "legislator_id", "vote_id", "vote_type"],
            "votes": ["id", "bill_id"],
        }
        if not all(
            col in dataframe.columns for col in required_columns[dataframe_name]
        ):
            raise ValueError(
                f"{dataframe} file does not contain the expected columns: {required_columns[dataframe]}"
            )
        return True

    # This function will export a dataframe to a CSV file
    def export_dataframe(self, dataframe: pd.DataFrame, output_file: str):
        dataframe.to_csv(output_file, index=False)
        return output_file

    # This function will create a dataframe with the number of support and oppose votes for each legislator and export it to a CSV file
    def legislator_votes_support_oppose(self):
        # Mapeia vote_type: 1 = support, 2 = oppose
        vote_map = {1: "num_supported_bills", 2: "num_opposed_bills"}
        counts = (
            self.vote_results[self.vote_results["vote_type"].isin([1, 2])]
            .assign(vote_type=lambda x: x["vote_type"].map(vote_map))
            .groupby(["legislator_id", "vote_type"], as_index=False)
            .size()
            .pivot_table(
                index="legislator_id", columns="vote_type", values="size", fill_value=0
            )
            .reset_index()
        )

        for col in ["num_supported_bills", "num_opposed_bills"]:
            if col not in counts.columns:
                counts[col] = 0

        result_df = (
            self.legislators[["id", "name"]]
            .merge(counts.rename(columns={"legislator_id": "id"}), on="id", how="left")
            .fillna({"num_supported_bills": 0, "num_opposed_bills": 0})
            .astype({"num_supported_bills": int, "num_opposed_bills": int})
        )
        result_df = result_df.reindex(
            columns=["id", "name", "num_supported_bills", "num_opposed_bills"]
        )

        output_file = "legislators-support-oppose-count.csv"
        return self.export_dataframe(result_df, output_file)

    # This function will create a dataframe with the number of support and oppose votes for each bill and export it to a CSV file
    def bills_votes_support_oppose_count(self):
        vote_counts_df = (
            self.vote_results[self.vote_results["vote_type"].isin([1, 2])]
            .groupby(["vote_id", "vote_type"])
            .size()
            .unstack(fill_value=0)
        )
        vote_counts_df.columns = ["support_count", "opposer_count"]

        bills_df = (
            self.votes[["id", "bill_id"]]
            .merge(
                self.bills[["id", "title", "sponsor_id"]],
                left_on="bill_id",
                right_on="id",
            )
            .rename(columns={"id_x": "vote_id"})
            .drop(columns=["id_y"])
        )

        sponsors_df = self.legislators[["id", "name"]].rename(
            columns={"id": "sponsor_id", "name": "primary_sponsor"}
        )

        result_df = (
            vote_counts_df.merge(bills_df, on="vote_id")
            .merge(sponsors_df, on="sponsor_id", how="left")
            .fillna({"primary_sponsor": "Unknown"})
            .rename(columns={"bill_id": "id", "title": "title"})[
                ["id", "title", "support_count", "opposer_count", "primary_sponsor"]
            ]
        )
        result_df = result_df.reindex(
            columns=["id", "title", "support_count", "opposer_count", "primary_sponsor"]
        )

        output_file = "bills.csv"
        return self.export_dataframe(result_df, output_file)
