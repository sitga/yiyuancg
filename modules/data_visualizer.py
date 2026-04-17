"""
医疗数据可视化模块
负责生成患者就诊数据的可视化图表
"""

from typing import Any, Dict, Optional
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from core.base import BaseProcessor
from utils.exceptions import DataVisualizeError, ValidationError
from utils.validators import validate_dataframe
from utils.file_utils import save_figure


class MedicalDataVisualizer(BaseProcessor):
    """
    医疗数据可视化器
    
    负责生成患者就诊数据的可视化图表，包括年龄分布直方图、
    科室治疗费用箱线图、月度趋势折线图、疾病多维对比雷达图等。
    
    Attributes:
        df: 数据框
        analysis_results: 分析结果字典
        config: 配置字典
        colors: 颜色配置
    """
    
    def __init__(
        self,
        df: pd.DataFrame,
        analysis_results: Dict[str, Any],
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据可视化器
        
        Args:
            df: 数据框
            analysis_results: 分析结果字典
            config: 配置字典，可选
        
        Raises:
            ValidationError: 参数校验失败时抛出
        """
        super().__init__(config)
        
        self.df = validate_dataframe(df)
        self.analysis_results = analysis_results
        
        self._init_config()
        self._setup_matplotlib()
    
    def _init_config(self) -> None:
        """初始化可视化配置"""
        if self.config:
            viz_config = self.config.get("visualization", {})
            
            color_config = viz_config.get("colors", {})
            self.colors = {
                "primary": color_config.get("primary", "#2E86AB"),
                "secondary": color_config.get("secondary", "#A23B72"),
                "accent": color_config.get("accent", "#F18F01"),
                "success": color_config.get("success", "#C73E1D"),
                "neutral": color_config.get("neutral", "#6B7280")
            }
            
            fig_config = viz_config.get("figure", {})
            self.fig_width = fig_config.get("width", 20)
            self.fig_height = fig_config.get("height", 16)
            self.fig_dpi = fig_config.get("dpi", 150)
            
            output_config = self.config.get("output", {})
            self.chart_filename = output_config.get("chart_filename", "medical_analysis_charts.png")
        else:
            self._use_default_config()
    
    def _use_default_config(self) -> None:
        """使用默认配置"""
        self.colors = {
            "primary": "#2E86AB",
            "secondary": "#A23B72",
            "accent": "#F18F01",
            "success": "#C73E1D",
            "neutral": "#6B7280"
        }
        self.fig_width = 20
        self.fig_height = 16
        self.fig_dpi = 150
        self.chart_filename = "medical_analysis_charts.png"
    
    def _setup_matplotlib(self) -> None:
        """配置matplotlib中文显示"""
        plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
        plt.rcParams["axes.unicode_minus"] = False
    
    def validate(self) -> bool:
        """
        校验可视化器配置
        
        Returns:
            bool: 校验是否通过
        
        Raises:
            ValidationError: 校验失败时抛出
        """
        if self.df is None or self.df.empty:
            raise ValidationError("数据框不能为空")
        
        if not self.analysis_results:
            self.logger.warning("分析结果为空，部分图表可能无法生成")
        
        return True
    
    def run(self, show: bool = True) -> plt.Figure:
        """
        执行可视化生成
        
        Args:
            show: 是否显示图表，默认True
        
        Returns:
            plt.Figure: 生成的图表对象
        
        Raises:
            DataVisualizeError: 可视化生成失败时抛出
        """
        self._log_start("可视化图表生成")
        
        try:
            self.validate()
            
            fig = self._create_figure()
            
            save_figure(fig, self.chart_filename, dpi=self.fig_dpi)
            
            if show:
                plt.show()
            
            self._result = fig
            self._log_complete(f"图表已保存至 {self.chart_filename}")
            return fig
            
        except ValidationError:
            raise
        except Exception as e:
            self._log_error("可视化图表生成", e)
            raise DataVisualizeError(f"可视化生成失败: {e}")
    
    def _create_figure(self) -> plt.Figure:
        """
        创建包含所有子图的大图
        
        Returns:
            plt.Figure: 图表对象
        """
        fig = plt.figure(figsize=(self.fig_width, self.fig_height))
        
        self._plot_age_distribution(fig, 221)
        self._plot_cost_boxplot(fig, 222)
        self._plot_monthly_trends(fig, 223)
        self._plot_disease_radar(fig, 224)
        
        plt.tight_layout(pad=3.0)
        
        return fig
    
    def _plot_age_distribution(self, fig: plt.Figure, position: int) -> None:
        """
        绘制年龄分布直方图（按性别分组）
        
        Args:
            fig: 图表对象
            position: 子图位置
        """
        ax = fig.add_subplot(position)
        
        if "性别" not in self.df.columns or "年龄" not in self.df.columns:
            self.logger.warning("缺少'性别'或'年龄'列，跳过年龄分布图")
            return
        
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
        ax.set_title("患者年龄分布（按性别分组）", fontsize=13, fontweight="bold", pad=15)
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
        绘制科室治疗费用箱线图
        
        Args:
            fig: 图表对象
            position: 子图位置
        """
        ax = fig.add_subplot(position)
        
        if "就诊科室" not in self.df.columns or "治疗费用" not in self.df.columns:
            self.logger.warning("缺少'就诊科室'或'治疗费用'列，跳过费用箱线图")
            return
        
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
        ax.set_title("各科室治疗费用分布（箱线图）", fontsize=13, fontweight="bold", pad=15)
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.3, linestyle="--")
        ax.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, p: f"{x/10000:.0f}万")
        )
    
    def _plot_monthly_trends(self, fig: plt.Figure, position: int) -> None:
        """
        绘制月度就诊量与住院天数双趋势折线图
        
        Args:
            fig: 图表对象
            position: 子图位置
        """
        ax1 = fig.add_subplot(position)
        
        monthly_trends = self.analysis_results.get("月度趋势", {})
        if not monthly_trends:
            self.logger.warning("缺少月度趋势数据，跳过月度趋势图")
            return
        
        months = list(monthly_trends.get("就诊量", {}).keys())
        visits = list(monthly_trends.get("就诊量", {}).values())
        avg_days = list(monthly_trends.get("平均住院天数", {}).values())
        
        if not months:
            self.logger.warning("月度趋势数据为空，跳过月度趋势图")
            return
        
        x = range(len(months))
        
        color1 = self.colors["primary"]
        ax1.set_xlabel("月份", fontsize=11, fontweight="bold")
        ax1.set_ylabel("就诊量（人次）", color=color1, fontsize=11, fontweight="bold")
        line1 = ax1.plot(
            x, visits,
            color=color1,
            linewidth=2.5,
            marker="o",
            markersize=6,
            label="就诊量"
        )
        ax1.tick_params(axis="y", labelcolor=color1)
        ax1.set_xticks(list(x)[::2])
        ax1.set_xticklabels(months[::2], rotation=45, ha="right")
        
        ax2 = ax1.twinx()
        color2 = self.colors["secondary"]
        ax2.set_ylabel("平均住院天数（天）", color=color2, fontsize=11, fontweight="bold")
        line2 = ax2.plot(
            x, avg_days,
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
        
        ax1.set_title("月度就诊量与住院天数趋势", fontsize=13, fontweight="bold", pad=15)
        ax1.grid(axis="y", alpha=0.3, linestyle="--")
    
    def _plot_disease_radar(self, fig: plt.Figure, position: int) -> None:
        """
        绘制疾病多维对比雷达图
        
        Args:
            fig: 图表对象
            position: 子图位置
        """
        ax = fig.add_subplot(position, projection="polar")
        
        dept_stats = self.analysis_results.get("科室统计", {})
        if not dept_stats:
            self.logger.warning("缺少科室统计数据，跳过雷达图")
            return
        
        departments = list(dept_stats.get("就诊量", {}).keys())[:6]
        if not departments:
            self.logger.warning("科室统计数据为空，跳过雷达图")
            return
        
        visits = [dept_stats["就诊量"].get(d, 0) for d in departments]
        avg_costs = [dept_stats["平均费用"].get(d, 0) for d in departments]
        avg_days = [dept_stats["平均住院天数"].get(d, 0) for d in departments]
        
        max_visit = max(visits) if max(visits) > 0 else 1
        max_cost = max(avg_costs) if max(avg_costs) > 0 else 1
        max_days = max(avg_days) if max(avg_days) > 0 else 1
        
        visits_norm = [v / max_visit for v in visits]
        costs_norm = [c / max_cost for c in avg_costs]
        days_norm = [d / max_days for d in avg_days]
        
        angles = np.linspace(0, 2 * np.pi, len(departments), endpoint=False).tolist()
        
        visits_norm += visits_norm[:1]
        costs_norm += costs_norm[:1]
        days_norm += days_norm[:1]
        angles += angles[:1]
        departments_extended = departments + [departments[0]]
        
        ax.plot(angles, visits_norm, "o-", linewidth=2, label="就诊量", color=self.colors["primary"])
        ax.fill(angles, visits_norm, alpha=0.25, color=self.colors["primary"])
        
        ax.plot(angles, costs_norm, "s-", linewidth=2, label="平均费用", color=self.colors["secondary"])
        ax.fill(angles, costs_norm, alpha=0.25, color=self.colors["secondary"])
        
        ax.plot(angles, days_norm, "^-", linewidth=2, label="平均住院天数", color=self.colors["accent"])
        ax.fill(angles, days_norm, alpha=0.25, color=self.colors["accent"])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(departments, fontsize=9)
        ax.set_title("科室多维对比雷达图", fontsize=13, fontweight="bold", pad=20)
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.0), fontsize=9)
