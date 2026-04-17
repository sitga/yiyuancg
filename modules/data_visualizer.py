"""
Medical data visualization module.
Generates comprehensive visualization charts for medical analysis results.
"""

from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings

from core import BaseProcessor
from config import config
from utils import (
    DataVisualizationError,
    validate_dataframe,
    save_figure
)

warnings.filterwarnings("ignore")


class MedicalDataVisualizer(BaseProcessor):
    """
    Medical data visualizer generating comprehensive analytical charts.

    Creates age distribution histograms, cost boxplots, monthly trend lines,
    and disease comparison radar charts.
    """

    REQUIRED_COLUMNS = [
        "年龄", "性别", "就诊科室", "疾病诊断",
        "治疗费用", "住院天数", "治愈状态", "月份"
    ]

    def __init__(self, df: pd.DataFrame, analysis_results: Optional[Dict[str, Any]] = None):
        """
        Initialize medical data visualizer.

        Args:
            df: Cleaned DataFrame to visualize
            analysis_results: Pre-computed analysis results (optional)
        """
        super().__init__()

        self.df = validate_dataframe(df, "df", self.REQUIRED_COLUMNS)
        self.analysis_results = analysis_results or {}

        self.colors = config.get("visualization.colors")
        self._setup_chinese_font()

        self.logger.info(f"Initialized MedicalDataVisualizer with {len(self.df)} records")

    def _setup_chinese_font(self) -> None:
        """Configure matplotlib to support Chinese characters."""
        font_family = config.get("visualization.font_family")
        plt.rcParams["font.sans-serif"] = font_family
        plt.rcParams["axes.unicode_minus"] = False

    def validate(self) -> bool:
        """
        Validate visualization prerequisites.

        Returns:
            True if validation passes

        Raises:
            DataVisualizationError: If validation fails
        """
        if len(self.df) < 10:
            raise DataVisualizationError(
                f"Insufficient data for visualization: {len(self.df)} records"
            )

        return True

    def run(self, output_path: str = "medical_analysis_charts.png") -> None:
        """
        Execute visualization pipeline and save results.

        Args:
            output_path: Path to save the generated chart

        Raises:
            DataVisualizationError: If visualization fails
        """
        try:
            self.logger.info("Starting medical data visualization...")
            self.validate()

            fig = plt.figure(figsize=tuple(config.get("visualization.figure_size")))

            self._plot_age_distribution(fig, 221)
            self._plot_cost_boxplot(fig, 222)
            self._plot_monthly_trends(fig, 223)
            self._plot_disease_radar(fig, 224)

            plt.tight_layout(pad=3.0)

            save_figure(
                fig,
                output_path,
                dpi=config.get("visualization.dpi"),
                bbox_inches="tight",
                facecolor="white",
                edgecolor="none"
            )

            self.logger.info(f"Visualization completed. Chart saved to {output_path}")

        except Exception as e:
            raise DataVisualizationError(
                f"Data visualization failed: {str(e)}"
            ) from e

    def _plot_age_distribution(self, fig: plt.Figure, position: int) -> None:
        """
        Plot age distribution histogram grouped by gender.

        Args:
            fig: Matplotlib figure object
            position: Subplot position (e.g., 221 for 2x2 grid, first position)
        """
        ax = fig.add_subplot(position)

        male_ages = self.df[self.df["性别"] == "男"]["年龄"]
        female_ages = self.df[self.df["性别"] == "女"]["年龄"]

        bins = np.arange(0, 101, 5)
        ax.hist(
            [male_ages, female_ages],
            bins=bins,
            alpha=0.7,
            label=["男", "女"],
            color=[self.colors["primary"], self.colors["secondary"]],
            edgecolor="white",
            linewidth=0.5
        )

        ax.set_xlabel("年龄", fontsize=11, fontweight="bold")
        ax.set_ylabel("患者人数", fontsize=11, fontweight="bold")
        ax.set_title(
            "患者年龄分布（按性别分组）",
            fontsize=13,
            fontweight="bold",
            pad=15
        )
        ax.legend(loc="upper right", fontsize=10)
        ax.grid(axis="y", alpha=0.3, linestyle="--")
        ax.set_xlim(0, 100)

        ax.text(
            0.02, 0.98,
            f"男性: {len(male_ages)}人\n女性: {len(female_ages)}人",
            transform=ax.transAxes,
            fontsize=9,
            verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5)
        )

    def _plot_cost_boxplot(self, fig: plt.Figure, position: int) -> None:
        """
        Plot boxplot of treatment costs by department.

        Args:
            fig: Matplotlib figure object
            position: Subplot position
        """
        ax = fig.add_subplot(position)

        dept_costs = []
        dept_labels = []
        for dept in self.df["就诊科室"].unique():
            costs = self.df[self.df["就诊科室"] == dept]["治疗费用"]
            dept_costs.append(costs)
            dept_labels.append(dept)

        medians = [np.median(costs) for costs in dept_costs]
        sorted_indices = np.argsort(medians)[::-1]
        dept_costs = [dept_costs[i] for i in sorted_indices]
        dept_labels = [dept_labels[i] for i in sorted_indices]

        bp = ax.boxplot(
            dept_costs,
            labels=dept_labels,
            patch_artist=True,
            showmeans=True,
            meanline=True
        )

        colors_list = plt.cm.Set3(np.linspace(0, 1, len(dept_labels)))
        for patch, color in zip(bp["boxes"], colors_list):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        for i, costs in enumerate(dept_costs):
            q1, q3 = np.percentile(costs, [25, 75])
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = costs[(costs < lower_bound) | (costs > upper_bound)]
            if len(outliers) > 0:
                ax.scatter(
                    [i + 1] * len(outliers),
                    outliers,
                    color="red",
                    s=10,
                    alpha=0.5,
                    zorder=3
                )

        ax.set_ylabel("治疗费用（元）", fontsize=11, fontweight="bold")
        ax.set_title(
            "各科室治疗费用分布（箱线图）",
            fontsize=13,
            fontweight="bold",
            pad=15
        )
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.3, linestyle="--")
        ax.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, p: f"{x / 10000:.0f}万")
        )

    def _plot_monthly_trends(self, fig: plt.Figure, position: int) -> None:
        """
        Plot dual-axis monthly trends for visits and hospital stay duration.

        Args:
            fig: Matplotlib figure object
            position: Subplot position
        """
        ax1 = fig.add_subplot(position)

        monthly_data = self.df.groupby("月份", observed=True).agg({
            "患者ID": "count",
            "住院天数": "mean"
        }).reset_index()

        x = range(len(monthly_data))
        months = monthly_data["月份"].tolist()

        color1 = self.colors["primary"]
        ax1.set_xlabel("月份", fontsize=11, fontweight="bold")
        ax1.set_ylabel(
            "就诊量（人次）",
            color=color1,
            fontsize=11,
            fontweight="bold"
        )
        line1 = ax1.plot(
            x,
            monthly_data["患者ID"],
            color=color1,
            linewidth=2.5,
            marker="o",
            markersize=6,
            label="就诊量"
        )
        ax1.tick_params(axis="y", labelcolor=color1)
        ax1.set_xticks(x[::2])
        ax1.set_xticklabels(
            [m for i, m in enumerate(months) if i % 2 == 0],
            rotation=45
        )
        ax1.grid(alpha=0.3, linestyle="--")

        ax2 = ax1.twinx()
        color2 = self.colors["accent"]
        ax2.set_ylabel(
            "平均住院天数（天）",
            color=color2,
            fontsize=11,
            fontweight="bold"
        )
        line2 = ax2.plot(
            x,
            monthly_data["住院天数"],
            color=color2,
            linewidth=2.5,
            marker="s",
            markersize=6,
            linestyle="--",
            label="平均住院天数"
        )
        ax2.tick_params(axis="y", labelcolor=color2)

        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc="upper left", fontsize=10)

        ax1.set_title(
            "月度就诊量与平均住院天数趋势",
            fontsize=13,
            fontweight="bold",
            pad=15
        )

    def _plot_disease_radar(self, fig: plt.Figure, position: int) -> None:
        """
        Plot radar chart comparing multiple metrics for top diseases.

        Args:
            fig: Matplotlib figure object
            position: Subplot position
        """
        ax = fig.add_subplot(position, projection="polar")

        top_diseases = self.df["疾病诊断"].value_counts().head(6).index.tolist()

        disease_metrics = []
        for disease in top_diseases:
            disease_df = self.df[self.df["疾病诊断"] == disease]

            visit_count = len(disease_df)
            avg_cost = disease_df["治疗费用"].mean()
            cure_rate = (disease_df["治愈状态"] == "治愈").mean() * 100
            avg_days = disease_df["住院天数"].mean()

            disease_metrics.append({
                "disease": disease,
                "就诊量": visit_count,
                "平均费用": avg_cost,
                "治愈率": cure_rate,
                "平均住院天数": avg_days
            })

        metrics_df = pd.DataFrame(disease_metrics)
        for col in ["就诊量", "平均费用", "治愈率", "平均住院天数"]:
            metrics_df[col] = (
                (metrics_df[col] - metrics_df[col].min()) /
                (metrics_df[col].max() - metrics_df[col].min()) * 100
            )

        categories = ["就诊量", "平均费用", "治愈率", "平均住院天数"]
        n_categories = len(categories)
        angles = [n / float(n_categories) * 2 * np.pi for n in range(n_categories)]
        angles += angles[:1]

        colors_list = [
            self.colors["primary"],
            self.colors["secondary"],
            self.colors["accent"],
            self.colors["success"],
            "#8E44AD",
            "#16A085"
        ]

        for i, row in metrics_df.iterrows():
            values = row[categories].tolist()
            values += values[:1]

            ax.plot(
                angles,
                values,
                "o-",
                linewidth=2,
                label=row["disease"],
                color=colors_list[i % len(colors_list)]
            )
            ax.fill(
                angles,
                values,
                alpha=0.1,
                color=colors_list[i % len(colors_list)]
            )

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=10)
        ax.set_ylim(0, 100)
        ax.set_title(
            "主要疾病多维对比雷达图",
            fontsize=13,
            fontweight="bold",
            pad=20
        )
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=9)
        ax.grid(True)
