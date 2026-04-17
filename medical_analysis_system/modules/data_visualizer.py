"""
数据可视化模块

负责生成医疗数据分析的可视化图表。
"""

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from medical_analysis_system.core.base_processor import BaseDataProcessor
from medical_analysis_system.config import get_config
from medical_analysis_system.utils.exceptions import DataVisualizeError
from medical_analysis_system.utils.file_utils import save_figure


class DataVisualizer(BaseDataProcessor):
    """
    医疗数据可视化器

    根据分析结果生成多种类型的可视化图表。

    Attributes:
        df: 要可视化的DataFrame
        analysis_results: 分析结果字典
        colors: 颜色配置
    """

    def __init__(
        self,
        df: Optional[pd.DataFrame] = None,
        analysis_results: Optional[Dict[str, Any]] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        初始化数据可视化器

        Args:
            df: 要可视化的DataFrame
            analysis_results: 分析结果字典
            config: 可视化配置参数
        """
        super().__init__("数据可视化", config)
        self.df = df
        self.analysis_results = analysis_results or {}
        self._setup_matplotlib()
        self._load_colors()

    def _setup_matplotlib(self) -> None:
        """配置matplotlib中文字体"""
        font_families = get_config(
            'visualization.font_family',
            ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        )
        plt.rcParams['font.sans-serif'] = font_families
        plt.rcParams['axes.unicode_minus'] = False

    def _load_colors(self) -> None:
        """加载颜色配置"""
        colors_config = get_config('visualization.colors', {})
        self.colors = {
            'primary': colors_config.get('primary', '#2E86AB'),
            'secondary': colors_config.get('secondary', '#A23B72'),
            'accent': colors_config.get('accent', '#F18F01'),
            'success': colors_config.get('success', '#C73E1D'),
            'neutral': colors_config.get('neutral', '#6B7280')
        }

    def run(
        self,
        data: Optional[pd.DataFrame] = None,
        analysis_results: Optional[Dict[str, Any]] = None,
        save_path: Optional[str] = None,
        show: bool = True
    ) -> Figure:
        """
        执行可视化流程

        Args:
            data: 要可视化的DataFrame
            analysis_results: 分析结果字典
            save_path: 图表保存路径
            show: 是否显示图表

        Returns:
            matplotlib Figure对象

        Raises:
            DataVisualizeError: 可视化失败时抛出
        """
        if data is not None:
            self.df = data
        if analysis_results is not None:
            self.analysis_results = analysis_results

        if self.df is None:
            raise DataVisualizeError("未提供要可视化的数据")

        self.log_start()

        try:
            # 创建大图
            fig_size = get_config('visualization.figure_size', {})
            fig = plt.figure(
                figsize=(
                    fig_size.get('width', 20),
                    fig_size.get('height', 16)
                )
            )

            # 1. 年龄分布直方图（按性别分组）
            self._plot_age_distribution(fig, 221)

            # 2. 科室治疗费用箱线图
            self._plot_cost_boxplot(fig, 222)

            # 3. 月度就诊量与住院天数双趋势折线图
            self._plot_monthly_trends(fig, 223)

            # 4. 疾病多维对比雷达图
            self._plot_disease_radar(fig, 224)

            plt.tight_layout(pad=3.0)

            # 保存图表
            if save_path is None:
                save_path = get_config(
                    'visualization.output_filename',
                    'medical_analysis_charts.png'
                )

            dpi = get_config('visualization.dpi', 150)
            save_figure(fig, save_path, dpi=dpi)

            if show:
                plt.show()

            self.log_end(f"图表已保存至 {save_path}")
            return fig

        except Exception as e:
            error_msg = f"数据可视化失败: {e}"
            self.logger.error(error_msg)
            raise DataVisualizeError(error_msg)

    def _plot_age_distribution(self, fig: Figure, position: int) -> None:
        """
        绘制年龄分布直方图（按性别分组）

        Args:
            fig: Figure对象
            position: 子图位置
        """
        ax = fig.add_subplot(position)

        male_ages = self.df[self.df['性别'] == '男']['年龄']
        female_ages = self.df[self.df['性别'] == '女']['年龄']

        bins = np.arange(0, 101, 5)
        ax.hist(
            [male_ages, female_ages],
            bins=bins,
            alpha=0.7,
            label=['男', '女'],
            color=[self.colors['primary'], self.colors['secondary']],
            edgecolor='white',
            linewidth=0.5
        )

        ax.set_xlabel('年龄', fontsize=11, fontweight='bold')
        ax.set_ylabel('患者人数', fontsize=11, fontweight='bold')
        ax.set_title(
            '患者年龄分布（按性别分组）',
            fontsize=13,
            fontweight='bold',
            pad=15
        )
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_xlim(0, 100)

        # 添加统计信息
        ax.text(
            0.02, 0.98,
            f'男性: {len(male_ages)}人\n女性: {len(female_ages)}人',
            transform=ax.transAxes,
            fontsize=9,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5)
        )

    def _plot_cost_boxplot(self, fig: Figure, position: int) -> None:
        """
        绘制科室治疗费用箱线图

        Args:
            fig: Figure对象
            position: 子图位置
        """
        ax = fig.add_subplot(position)

        # 准备数据
        dept_costs = []
        dept_labels = []
        for dept in self.df['就诊科室'].unique():
            costs = self.df[self.df['就诊科室'] == dept]['治疗费用']
            dept_costs.append(costs)
            dept_labels.append(dept)

        # 按中位数排序
        medians = [np.median(costs) for costs in dept_costs]
        sorted_indices = np.argsort(medians)[::-1]
        dept_costs = [dept_costs[i] for i in sorted_indices]
        dept_labels = [dept_labels[i] for i in sorted_indices]

        # 绘制箱线图
        bp = ax.boxplot(
            dept_costs,
            labels=dept_labels,
            patch_artist=True,
            showmeans=True,
            meanline=True
        )

        # 设置颜色
        colors_list = plt.cm.Set3(np.linspace(0, 1, len(dept_labels)))
        for patch, color in zip(bp['boxes'], colors_list):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        # 标注异常值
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
                    color='red',
                    s=10,
                    alpha=0.5,
                    zorder=3
                )

        ax.set_ylabel('治疗费用（元）', fontsize=11, fontweight='bold')
        ax.set_title(
            '各科室治疗费用分布（箱线图）',
            fontsize=13,
            fontweight='bold',
            pad=15
        )
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, p: f'{x / 10000:.0f}万')
        )

    def _plot_monthly_trends(self, fig: Figure, position: int) -> None:
        """
        绘制月度就诊量与住院天数双趋势折线图

        Args:
            fig: Figure对象
            position: 子图位置
        """
        ax1 = fig.add_subplot(position)

        monthly_data = self.df.groupby('月份').agg({
            '患者ID': 'count',
            '住院天数': 'mean'
        }).reset_index()

        x = range(len(monthly_data))
        months = monthly_data['月份'].tolist()

        # 主Y轴：就诊量
        color1 = self.colors['primary']
        ax1.set_xlabel('月份', fontsize=11, fontweight='bold')
        ax1.set_ylabel(
            '就诊量（人次）',
            color=color1,
            fontsize=11,
            fontweight='bold'
        )
        line1 = ax1.plot(
            x,
            monthly_data['患者ID'],
            color=color1,
            linewidth=2.5,
            marker='o',
            markersize=6,
            label='就诊量'
        )
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.set_xticks(x[::2])
        ax1.set_xticklabels([months[i] for i in range(0, len(months), 2)], rotation=45)

        # 次Y轴：平均住院天数
        ax2 = ax1.twinx()
        color2 = self.colors['accent']
        ax2.set_ylabel(
            '平均住院天数',
            color=color2,
            fontsize=11,
            fontweight='bold'
        )
        line2 = ax2.plot(
            x,
            monthly_data['住院天数'],
            color=color2,
            linewidth=2.5,
            marker='s',
            markersize=6,
            linestyle='--',
            label='平均住院天数'
        )
        ax2.tick_params(axis='y', labelcolor=color2)

        # 标题和图例
        ax1.set_title(
            '月度就诊量与平均住院天数趋势',
            fontsize=13,
            fontweight='bold',
            pad=15
        )

        # 合并图例
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left', fontsize=10)

        ax1.grid(alpha=0.3, linestyle='--')

    def _plot_disease_radar(self, fig: Figure, position: int) -> None:
        """
        绘制疾病多维对比雷达图

        Args:
            fig: Figure对象
            position: 子图位置
        """
        ax = fig.add_subplot(position, projection='polar')

        # 选择就诊量前6的疾病
        top_diseases = self.df['疾病诊断'].value_counts().head(6).index.tolist()

        # 计算各疾病的指标
        disease_metrics = {}
        for disease in top_diseases:
            disease_df = self.df[self.df['疾病诊断'] == disease]
            metrics = {
                '就诊量': len(disease_df),
                '平均费用': disease_df['治疗费用'].mean(),
                '平均住院天数': disease_df['住院天数'].mean(),
                '治愈率': (disease_df['治愈状态'] == '治愈').mean() * 100
            }
            disease_metrics[disease] = metrics

        # 标准化指标到0-1范围
        categories = ['就诊量', '平均费用', '平均住院天数', '治愈率']
        n_categories = len(categories)

        # 计算每个指标的最大值用于标准化
        max_values = {}
        for cat in categories:
            max_values[cat] = max(
                disease_metrics[d][cat] for d in top_diseases
            )

        # 设置角度
        angles = np.linspace(0, 2 * np.pi, n_categories, endpoint=False).tolist()
        angles += angles[:1]

        # 绘制每个疾病
        colors = plt.cm.tab10(np.linspace(0, 1, len(top_diseases)))

        for i, (disease, metrics) in enumerate(disease_metrics.items()):
            values = [
                metrics[cat] / max_values[cat] if max_values[cat] > 0 else 0
                for cat in categories
            ]
            values += values[:1]

            ax.plot(
                angles,
                values,
                'o-',
                linewidth=2,
                label=disease,
                color=colors[i]
            )
            ax.fill(angles, values, alpha=0.15, color=colors[i])

        # 设置标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=10)
        ax.set_ylim(0, 1)

        ax.set_title(
            '主要疾病多维指标对比',
            fontsize=13,
            fontweight='bold',
            pad=20
        )
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0), fontsize=9)

    def get_figure(self) -> Optional[Figure]:
        """
        获取当前图表

        Returns:
            当前Figure对象或None
        """
        return plt.gcf() if plt.get_fignums() else None
