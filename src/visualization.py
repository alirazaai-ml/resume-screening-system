"""
Visualization utilities for resume ranking outputs.
"""

import io
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
from matplotlib import cm

logger = logging.getLogger(__name__)


class RankingVisualizer:
    """Create professional visual artifacts for ranking results."""

    @staticmethod
    def summarize_scores(
        scores: List[float],
        top_k: Optional[int] = None,
    ) -> Dict[str, float]:
        """Compute useful match-score summary values for dashboard metrics."""
        if not scores:
            return {
                "candidate_count": 0,
                "top_score": 0.0,
                "second_score": 0.0,
                "average_top_k": 0.0,
                "median_score": 0.0,
                "score_spread": 0.0,
            }

        ordered = sorted(scores, reverse=True)
        selected = ordered[: top_k or len(ordered)]
        top_score = ordered[0]
        second_score = ordered[1] if len(ordered) > 1 else 0.0

        return {
            "candidate_count": float(len(scores)),
            "top_score": float(top_score),
            "second_score": float(second_score),
            "average_top_k": float(sum(selected) / len(selected)),
            "median_score": float(ordered[len(ordered) // 2]),
            "score_spread": float(top_score - ordered[-1]),
        }

    @staticmethod
    def build_ranking_figure(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        top_k: Optional[int] = None,
    ):
        """Build a horizontal bar chart figure for ranked resumes."""
        labels, values = RankingVisualizer.prepare_ranked_data(
            resume_filenames=resume_filenames,
            ranked_indices=ranked_indices,
            scores=scores,
            top_k=top_k,
        )

        if not labels:
            logger.warning("No ranking data available for visualization")
            return None

        plt.style.use("seaborn-v0_8-whitegrid")
        fig, ax = plt.subplots(figsize=(12, 7))

        positions = range(len(labels))
        scores_percent = [value * 100 for value in values]
        colors = cm.viridis([value / 100 for value in scores_percent])

        bars = ax.barh(positions, scores_percent, color=colors)
        ax.set_yticks(list(positions))
        ax.set_yticklabels(labels)
        ax.invert_yaxis()

        ax.set_xlabel("Similarity Score (%)")
        ax.set_ylabel("Resume")
        ax.set_title("Resume Ranking by Job Match Score")
        ax.set_xlim(left=0)

        if scores_percent:
            mean_score = sum(scores_percent) / len(scores_percent)
            ax.axvline(mean_score, color="#d62728", linestyle="--", linewidth=1.5, label="Average score")
            ax.legend(loc="lower right")

        for bar, score in zip(bars, scores_percent):
            ax.text(
                bar.get_width() + 0.5,
                bar.get_y() + bar.get_height() / 2,
                f"{score:.2f}%",
                va="center",
                fontsize=9,
            )

        fig.tight_layout()
        return fig

    @staticmethod
    def build_score_trend_figure(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        top_k: Optional[int] = None,
    ):
        """Build a line chart showing score ranking from best to worst."""
        labels, values = RankingVisualizer.prepare_ranked_data(
            resume_filenames=resume_filenames,
            ranked_indices=ranked_indices,
            scores=scores,
            top_k=top_k,
        )

        if not labels:
            return None

        score_percent = [value * 100 for value in values]
        ranks = list(range(1, len(score_percent) + 1))

        plt.style.use("seaborn-v0_8-whitegrid")
        fig, ax = plt.subplots(figsize=(11, 4.5))

        ax.plot(ranks, score_percent, marker="o", linewidth=2.5, color="#2C7FB8")
        ax.fill_between(ranks, score_percent, color="#2C7FB8", alpha=0.12)
        ax.set_xlabel("Rank")
        ax.set_ylabel("Similarity Score (%)")
        ax.set_title("Match Score Trend")
        ax.set_xticks(ranks)
        ax.set_ylim(bottom=0)

        for rank, label, score in zip(ranks, labels, score_percent):
            ax.annotate(
                f"{label}\n{score:.1f}%",
                (rank, score),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center",
                fontsize=8,
            )

        fig.tight_layout()
        return fig

    @staticmethod
    def prepare_ranked_data(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        top_k: Optional[int] = None,
    ) -> Tuple[List[str], List[float]]:
        """Map ranked indices to ordered filename and score lists."""
        if not ranked_indices:
            return [], []

        ordered = [(resume_filenames[idx], scores[idx]) for idx in ranked_indices]
        if top_k is not None and top_k > 0:
            ordered = ordered[:top_k]

        names = [item[0] for item in ordered]
        values = [item[1] for item in ordered]
        return names, values

    @staticmethod
    def save_ranking_plot(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        output_path: Path,
        top_k: Optional[int] = None,
        show_plot: bool = False,
    ) -> Optional[Path]:
        """Generate and save a horizontal bar chart for ranked resumes."""
        fig = RankingVisualizer.build_ranking_figure(
            resume_filenames=resume_filenames,
            ranked_indices=ranked_indices,
            scores=scores,
            top_k=top_k,
        )

        if fig is None:
            return None

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=160, bbox_inches="tight")
        logger.info(f"Saved ranking plot to: {output_path}")

        if show_plot:
            plt.show()

        plt.close(fig)
        return output_path

    @staticmethod
    def ranking_csv_bytes(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        top_k: Optional[int] = None,
    ) -> bytes:
        """Build ranking CSV content in memory."""
        labels, values = RankingVisualizer.prepare_ranked_data(
            resume_filenames=resume_filenames,
            ranked_indices=ranked_indices,
            scores=scores,
            top_k=top_k,
        )

        if not labels:
            logger.warning("No ranking data available for CSV export")
            return b""

        csv_buffer = io.StringIO()
        csv_buffer.write("rank,resume_filename,score,score_percent\n")
        for rank, (name, score) in enumerate(zip(labels, values), start=1):
            csv_buffer.write(f"{rank},{name},{score:.6f},{score * 100:.2f}\n")

        return csv_buffer.getvalue().encode("utf-8")

    @staticmethod
    def save_ranking_csv(
        resume_filenames: List[str],
        ranked_indices: List[int],
        scores: List[float],
        output_path: Path,
        top_k: Optional[int] = None,
    ) -> Optional[Path]:
        """Save ranking data in CSV format for downstream reporting."""
        csv_bytes = RankingVisualizer.ranking_csv_bytes(
            resume_filenames=resume_filenames,
            ranked_indices=ranked_indices,
            scores=scores,
            top_k=top_k,
        )

        if not csv_bytes:
            return None

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_bytes(csv_bytes)

        logger.info(f"Saved ranking CSV to: {output_path}")
        return output_path

