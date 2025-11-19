import pytest
import pandas as pd
import os
import tempfile
from pathlib import Path
from votes.results import VotesResults


class TestVotesResults:
    """Test suite for VotesResults class"""

    @pytest.fixture
    def fixture_path(self):
        """Return the path to the fixtures directory"""
        return Path(__file__).parent.parent / "votes" / "fixtures"

    @pytest.fixture
    def votes_results(self, fixture_path):
        """Create a VotesResults instance with fixture data"""
        return VotesResults(
            bills_file=str(fixture_path / "bills.csv"),
            legislators_file=str(fixture_path / "legislators.csv"),
            vote_results_file=str(fixture_path / "vote_results.csv"),
            votes_file=str(fixture_path / "votes.csv"),
        )

    def test_init_with_valid_files(self, fixture_path):
        """Test that VotesResults initializes correctly with valid files"""
        votes_results = VotesResults(
            bills_file=str(fixture_path / "bills.csv"),
            legislators_file=str(fixture_path / "legislators.csv"),
            vote_results_file=str(fixture_path / "vote_results.csv"),
            votes_file=str(fixture_path / "votes.csv"),
        )

        assert votes_results.bills is not None
        assert votes_results.legislators is not None
        assert votes_results.vote_results is not None
        assert votes_results.votes is not None
        assert isinstance(votes_results.bills, pd.DataFrame)
        assert isinstance(votes_results.legislators, pd.DataFrame)
        assert isinstance(votes_results.vote_results, pd.DataFrame)
        assert isinstance(votes_results.votes, pd.DataFrame)

    def test_init_with_missing_bills_file(self, fixture_path):
        """Test that FileNotFoundError is raised when bills file is missing"""
        with pytest.raises(FileNotFoundError, match="Bills file not found"):
            VotesResults(
                bills_file="nonexistent_bills.csv",
                legislators_file=str(fixture_path / "legislators.csv"),
                vote_results_file=str(fixture_path / "vote_results.csv"),
                votes_file=str(fixture_path / "votes.csv"),
            )

    def test_init_with_missing_legislators_file(self, fixture_path):
        """Test that FileNotFoundError is raised when legislators file is missing"""
        with pytest.raises(FileNotFoundError, match="Legislators file not found"):
            VotesResults(
                bills_file=str(fixture_path / "bills.csv"),
                legislators_file="nonexistent_legislators.csv",
                vote_results_file=str(fixture_path / "vote_results.csv"),
                votes_file=str(fixture_path / "votes.csv"),
            )

    def test_init_with_missing_vote_results_file(self, fixture_path):
        """Test that FileNotFoundError is raised when vote_results file is missing"""
        with pytest.raises(FileNotFoundError, match="Vote results file not found"):
            VotesResults(
                bills_file=str(fixture_path / "bills.csv"),
                legislators_file=str(fixture_path / "legislators.csv"),
                vote_results_file="nonexistent_vote_results.csv",
                votes_file=str(fixture_path / "votes.csv"),
            )

    def test_init_with_missing_votes_file(self, fixture_path):
        """Test that FileNotFoundError is raised when votes file is missing"""
        with pytest.raises(FileNotFoundError, match="Votes file not found"):
            VotesResults(
                bills_file=str(fixture_path / "bills.csv"),
                legislators_file=str(fixture_path / "legislators.csv"),
                vote_results_file=str(fixture_path / "vote_results.csv"),
                votes_file="nonexistent_votes.csv",
            )

    def test_export_dataframe(self, votes_results):
        """Test that export_dataframe creates a CSV file correctly"""
        test_df = pd.DataFrame(
            {"id": [1, 2, 3], "name": ["A", "B", "C"], "count": [10, 20, 30]}
        )

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False
        ) as tmp_file:
            output_path = tmp_file.name

        try:
            result_path = votes_results.export_dataframe(test_df, output_path)
            assert result_path == output_path
            assert os.path.exists(output_path)

            # Verify the content
            loaded_df = pd.read_csv(output_path)
            pd.testing.assert_frame_equal(loaded_df, test_df)
        finally:
            if os.path.exists(output_path):
                os.remove(output_path)

    def test_legislator_votes_support_oppose_structure(self, votes_results):
        """Test that legislator_votes_support_oppose returns correct structure"""
        output_file = votes_results.legislator_votes_support_oppose()

        assert os.path.exists(output_file)
        assert output_file == "legislators-support-oppose-count.csv"

        # Load and verify structure
        result_df = pd.read_csv(output_file)
        expected_columns = ["id", "name", "num_supported_bills", "num_opposed_bills"]
        assert list(result_df.columns) == expected_columns

        # Verify all legislators are present
        assert len(result_df) == len(votes_results.legislators)

        # Clean up
        if os.path.exists(output_file):
            os.remove(output_file)

    def test_legislator_votes_support_oppose_counts(self, votes_results):
        """Test that legislator_votes_support_oppose calculates counts correctly"""
        output_file = votes_results.legislator_votes_support_oppose()
        result_df = pd.read_csv(output_file)

        # Verify counts are non-negative integers
        assert all(result_df["num_supported_bills"] >= 0)
        assert all(result_df["num_opposed_bills"] >= 0)
        assert result_df["num_supported_bills"].dtype in [
            "int64",
            "int32",
            "Int64",
            "Int32",
        ]
        assert result_df["num_opposed_bills"].dtype in [
            "int64",
            "int32",
            "Int64",
            "Int32",
        ]

        # Verify specific counts based on fixture data
        # From vote_results.csv, we can manually verify some counts
        # For example, legislator 1269790 (Rashida Tlaib) has:
        # - vote_id 3321166: vote_type 1 (support)
        # - vote_id 3314452: vote_type 2 (oppose)
        # So: 1 support, 1 oppose

        tlaib_row = result_df[result_df["id"] == 1269790]
        if not tlaib_row.empty:
            assert tlaib_row.iloc[0]["num_supported_bills"] == 1
            assert tlaib_row.iloc[0]["num_opposed_bills"] == 1

        # Clean up
        if os.path.exists(output_file):
            os.remove(output_file)

    def test_bills_votes_support_oppose_count_structure(self, votes_results):
        """Test that bills_votes_support_oppose_count returns correct structure"""
        output_file = votes_results.bills_votes_support_oppose_count()

        assert os.path.exists(output_file)
        assert output_file == "bills.csv"

        # Load and verify structure
        result_df = pd.read_csv(output_file)
        expected_columns = [
            "id",
            "title",
            "support_count",
            "opposer_count",
            "primary_sponsor",
        ]
        assert list(result_df.columns) == expected_columns

        # Verify all votes are processed (should match number of votes)
        assert len(result_df) == len(votes_results.votes)

        # Clean up
        if os.path.exists(output_file):
            os.remove(output_file)

    def test_bills_votes_support_oppose_count_values(self, votes_results):
        """Test that bills_votes_support_oppose_count calculates values correctly"""
        output_file = votes_results.bills_votes_support_oppose_count()
        result_df = pd.read_csv(output_file)

        # Verify counts are non-negative integers
        assert all(result_df["support_count"] >= 0)
        assert all(result_df["opposer_count"] >= 0)
        assert result_df["support_count"].dtype in ["int64", "int32", "Int64", "Int32"]
        assert result_df["opposer_count"].dtype in ["int64", "int32", "Int64", "Int32"]

        # Verify primary_sponsor is a string
        assert all(isinstance(sponsor, str) for sponsor in result_df["primary_sponsor"])

        # Verify bill titles are present
        assert all(result_df["title"].notna())

        # Verify bill IDs match
        assert all(
            bill_id in votes_results.bills["id"].values for bill_id in result_df["id"]
        )

        # Clean up
        if os.path.exists(output_file):
            os.remove(output_file)

    def test_bills_votes_support_oppose_count_specific_bill(self, votes_results):
        """Test specific bill calculations based on fixture data"""
        output_file = votes_results.bills_votes_support_oppose_count()
        result_df = pd.read_csv(output_file)

        # From vote_results.csv:
        # vote_id 3321166 (bill 2952375) has:
        # - 13 oppose votes (vote_type 2)
        # - 6 support votes (vote_type 1)

        bill_2952375 = result_df[result_df["id"] == 2952375]
        if not bill_2952375.empty:
            row = bill_2952375.iloc[0]
            assert row["support_count"] == 6
            assert row["opposer_count"] == 13
            assert row["title"] == "H.R. 5376: Build Back Better Act"
            # Sponsor should be John Yarmuth (id 412211)
            assert "Yarmuth" in row["primary_sponsor"]

        # vote_id 3314452 (bill 2900994) has:
        # - 6 oppose votes (vote_type 2)
        # - 13 support votes (vote_type 1)

        bill_2900994 = result_df[result_df["id"] == 2900994]
        if not bill_2900994.empty:
            row = bill_2900994.iloc[0]
            assert row["support_count"] == 13
            assert row["opposer_count"] == 6
            assert row["title"] == "H.R. 3684: Infrastructure Investment and Jobs Act"

        # Clean up
        if os.path.exists(output_file):
            os.remove(output_file)

    def test_dataframe_types(self, votes_results):
        """Test that all loaded dataframes have correct types"""
        assert isinstance(votes_results.bills, pd.DataFrame)
        assert isinstance(votes_results.legislators, pd.DataFrame)
        assert isinstance(votes_results.vote_results, pd.DataFrame)
        assert isinstance(votes_results.votes, pd.DataFrame)

        # Verify required columns exist
        assert "id" in votes_results.bills.columns
        assert "title" in votes_results.bills.columns
        assert "sponsor_id" in votes_results.bills.columns

        assert "id" in votes_results.legislators.columns
        assert "name" in votes_results.legislators.columns

        assert "id" in votes_results.vote_results.columns
        assert "legislator_id" in votes_results.vote_results.columns
        assert "vote_id" in votes_results.vote_results.columns
        assert "vote_type" in votes_results.vote_results.columns

        assert "id" in votes_results.votes.columns
        assert "bill_id" in votes_results.votes.columns
