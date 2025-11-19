from votes.results import VotesResults


def main(
    bills_file=None, legislators_file=None, vote_results_file=None, votes_file=None
):
    """
    Main function that accepts 4 CSV files as keyword arguments.

    Args:
        bills: Path to bills.csv file
        legislators: Path to legislators.csv file
        vote_results: Path to vote_results.csv file
        votes: Path to votes.csv file
    """
    if (
        bills_file is None
        or legislators_file is None
        or vote_results_file is None
        or votes_file is None
    ):
        raise ValueError(
            "All 4 file paths must be provided: bills, legislators, vote_results, votes"
        )

    print(f"Bills file: {bills_file}")
    print(f"Legislators file: {legislators_file}")
    print(f"Vote results file: {vote_results_file}")
    print(f"Votes file: {votes_file}")

    votes_results = VotesResults(
        bills_file, legislators_file, vote_results_file, votes_file
    )
    votes_results.legislator_votes_support_oppose()
    votes_results.bills_votes_support_oppose_count()
    return


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Process voting data files")
    parser.add_argument(
        "--bills_file", type=str, required=True, help="Path to bills.csv"
    )
    parser.add_argument(
        "--legislators_file", type=str, required=True, help="Path to legislators.csv"
    )
    parser.add_argument(
        "--vote_results_file",
        type=str,
        required=True,
        dest="vote_results_file",
        help="Path to vote_results.csv",
    )
    parser.add_argument(
        "--votes_file",
        type=str,
        required=True,
        dest="votes_file",
        help="Path to votes.csv",
    )

    args = parser.parse_args()

    main(
        bills_file=args.bills_file,
        legislators_file=args.legislators_file,
        vote_results_file=args.vote_results_file,
        votes_file=args.votes_file,
    )
