"""
医院患者就诊数据分析系统 - 主程序入口

本程序提供完整的医疗数据分析流程：
1. 数据生成：生成模拟的就诊数据
2. 数据清洗：处理异常值和缺失值
3. 数据分析：多维度统计分析
4. 数据可视化：生成分析图表

使用方法:
    python main.py [--records N] [--seed S] [--output DIR]

示例:
    python main.py --records 50000 --seed 42 --output ./output
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root.parent))

from medical_analysis_system.modules import (
    DataGenerator,
    DataCleaner,
    DataAnalyzer,
    DataVisualizer
)
from medical_analysis_system.utils import (
    get_logger,
    save_dataframe,
    get_output_dir,
    MedicalAnalysisError
)


def parse_arguments() -> argparse.Namespace:
    """
    解析命令行参数

    Returns:
        解析后的参数命名空间
    """
    parser = argparse.ArgumentParser(
        description='医院患者就诊数据分析系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                          # 使用默认参数运行
  python main.py --records 100000         # 生成10万条记录
  python main.py --seed 123               # 使用指定随机种子
  python main.py --output ./my_output     # 指定输出目录
        """
    )

    parser.add_argument(
        '--records',
        type=int,
        default=None,
        help='要生成的记录数（默认：20000）'
    )

    parser.add_argument(
        '--seed',
        type=int,
        default=None,
        help='随机种子（默认：42）'
    )

    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出目录路径（默认：项目目录下的output文件夹）'
    )

    parser.add_argument(
        '--no-viz',
        action='store_true',
        help='跳过可视化步骤'
    )

    parser.add_argument(
        '--save-raw',
        action='store_true',
        help='保存原始未清洗的数据'
    )

    return parser.parse_args()


def run_analysis(
    n_records: Optional[int] = None,
    random_seed: Optional[int] = None,
    output_dir: Optional[Path] = None,
    enable_viz: bool = True,
    save_raw: bool = False
) -> None:
    """
    执行完整的分析流程

    Args:
        n_records: 要生成的记录数
        random_seed: 随机种子
        output_dir: 输出目录
        enable_viz: 是否启用可视化
        save_raw: 是否保存原始数据

    Raises:
        MedicalAnalysisError: 分析过程中发生错误
    """
    logger = get_logger(__name__)
    logger.info("=" * 60)
    logger.info("医院患者就诊数据分析系统启动")
    logger.info("=" * 60)

    # 确定输出目录
    if output_dir is None:
        output_dir = get_output_dir()
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"输出目录: {output_dir}")

    try:
        # 步骤1: 数据生成
        logger.info("\n" + "-" * 40)
        generator = DataGenerator(
            n_records=n_records,
            random_seed=random_seed
        )
        raw_df = generator.run()

        # 保存原始数据（可选）
        if save_raw:
            raw_path = output_dir / 'medical_data_raw.csv'
            save_dataframe(raw_df, raw_path)
            logger.info(f"原始数据已保存: {raw_path}")

        # 步骤2: 数据清洗
        logger.info("\n" + "-" * 40)
        cleaner = DataCleaner(raw_df)
        clean_df = cleaner.run()

        # 保存清洗后的数据
        clean_path = output_dir / 'medical_data_cleaned.csv'
        save_dataframe(clean_df, clean_path)

        # 输出清洗报告
        cleaning_report = cleaner.get_cleaning_report()
        logger.info("\n清洗报告:")
        for key, value in cleaning_report.items():
            if isinstance(value, dict):
                logger.info(f"  {key}:")
                for k, v in value.items():
                    logger.info(f"    {k}: {v}")
            else:
                logger.info(f"  {key}: {value}")

        # 步骤3: 数据分析
        logger.info("\n" + "-" * 40)
        analyzer = DataAnalyzer(clean_df)
        analysis_results = analyzer.run()

        # 打印分析报告
        analyzer.print_report()

        # 步骤4: 数据可视化
        if enable_viz:
            logger.info("\n" + "-" * 40)
            visualizer = DataVisualizer(clean_df, analysis_results)
            chart_path = output_dir / 'medical_analysis_charts.png'
            visualizer.run(save_path=str(chart_path), show=False)

        logger.info("\n" + "=" * 60)
        logger.info("分析流程全部完成")
        logger.info("=" * 60)
        logger.info(f"输出文件位置: {output_dir}")

    except MedicalAnalysisError as e:
        logger.error(f"分析过程出错: {e}")
        raise
    except Exception as e:
        logger.error(f"未预期的错误: {e}")
        raise MedicalAnalysisError(f"系统错误: {e}")


def main() -> int:
    """
    主函数

    Returns:
        退出码（0表示成功，1表示失败）
    """
    try:
        args = parse_arguments()

        run_analysis(
            n_records=args.records,
            random_seed=args.seed,
            output_dir=Path(args.output) if args.output else None,
            enable_viz=not args.no_viz,
            save_raw=args.save_raw
        )

        return 0

    except KeyboardInterrupt:
        print("\n操作被用户中断")
        return 130

    except MedicalAnalysisError as e:
        print(f"\n错误: {e}")
        return 1

    except Exception as e:
        print(f"\n未预期的错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
