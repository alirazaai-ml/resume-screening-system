"""Command-line entry point for the Resume Screening System."""

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DEFAULT_JOB_DESCRIPTION_PATH, DEFAULT_RESUME_FOLDER
from src.model import ResumeScreeningSystem
from src.visualization import RankingVisualizer


def build_arg_parser() -> argparse.ArgumentParser:
	"""Create and return CLI argument parser."""
	parser = argparse.ArgumentParser(description="Rank resumes against a job description")
	parser.add_argument("--resumes", default=DEFAULT_RESUME_FOLDER, help="Path to resumes folder")
	parser.add_argument("--job", default=DEFAULT_JOB_DESCRIPTION_PATH, help="Path to job description text file")
	parser.add_argument("--top-k", type=int, default=10, help="Number of top resumes to show/export")
	parser.add_argument("--output-dir", default="outputs", help="Directory for generated artifacts")
	parser.add_argument("--show-plot", action="store_true", help="Display plot window after generation")
	parser.add_argument("--skip-plot", action="store_true", help="Skip plot generation")
	parser.add_argument("--save-csv", action="store_true", help="Save ranking data as CSV")
	return parser


def main() -> None:
	"""Execute the CLI workflow."""
	logging.basicConfig(
		level=logging.INFO,
		format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
	)
	logger = logging.getLogger(__name__)

	args = build_arg_parser().parse_args()

	system = ResumeScreeningSystem()
	result = system.run_detailed(resume_folder=args.resumes, job_description_path=args.job)

	labels, values = RankingVisualizer.prepare_ranked_data(
		resume_filenames=result.resume_filenames,
		ranked_indices=result.ranked_indices,
		scores=result.scores,
		top_k=args.top_k,
	)

	logger.info("Top ranked resumes:")
	for rank, (name, score) in enumerate(zip(labels, values), start=1):
		logger.info(f"{rank:>2}. {name} -> {score:.4f} ({score * 100:.2f}%)")

	output_dir = Path(args.output_dir)

	if not args.skip_plot:
		RankingVisualizer.save_ranking_plot(
			resume_filenames=result.resume_filenames,
			ranked_indices=result.ranked_indices,
			scores=result.scores,
			top_k=args.top_k,
			output_path=output_dir / "ranking_plot.png",
			show_plot=args.show_plot,
		)

	if args.save_csv:
		RankingVisualizer.save_ranking_csv(
			resume_filenames=result.resume_filenames,
			ranked_indices=result.ranked_indices,
			scores=result.scores,
			top_k=args.top_k,
			output_path=output_dir / "ranking_results.csv",
		)


if __name__ == "__main__":
	main()

