"""
医院患者就诊数据分析系统 - 主程序入口
功能：数据生成、数据清洗、统计分析、可视化
技术栈：Python + Pandas + Matplotlib

使用方法：
    python main.py                    # 使用默认配置运行
    python main.py --records 50000    # 指定生成记录数
    python main.py --seed 123         # 指定随机种子
    python main.py --config config/settings.yaml  # 指定配置文件
"""

import argparse
import sys
from typing import Optional

from utils.logger import setup_logger, get_logger
from utils.file_utils import load_config, save_csv
from utils.exceptions import MedicalAnalysisError
from modules.data_generator import MedicalDataGenerator
from modules.data_cleaner import MedicalDataCleaner
from modules.data_analyzer import MedicalDataAnalyzer
from modules.data_visualizer import MedicalDataVisualizer


def parse_args() -> argparse.Namespace:
    """
    解析命令行参数
    
    Returns:
        argparse.Namespace: 解析后的参数对象
    """
    parser = argparse.ArgumentParser(
        description="医院患者就诊数据分析系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    python main.py                      # 使用默认配置运行
    python main.py --records 50000      # 生成50000条记录
    python main.py --seed 123           # 使用随机种子123
    python main.py --no-show            # 不显示图表窗口
        """
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default="config/settings.yaml",
        help="配置文件路径 (默认: config/settings.yaml)"
    )
    
    parser.add_argument(
        "--records",
        type=int,
        default=None,
        help="生成记录数 (默认从配置文件读取)"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="随机种子 (默认从配置文件读取)"
    )
    
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="不显示图表窗口"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="输出CSV文件路径 (默认从配置文件读取)"
    )
    
    return parser.parse_args()


def print_analysis_report(analysis_results: dict) -> None:
    """
    打印分析报告到控制台
    
    Args:
        analysis_results: 分析结果字典
    """
    logger = get_logger()
    logger.info("\n" + "=" * 60)
    logger.info("医疗数据分析报告")
    logger.info("=" * 60)
    
    if "年龄分布" in analysis_results:
        logger.info("\n【年龄分布统计】")
        for key, value in analysis_results["年龄分布"].items():
            logger.info(f"  {key}: {value}")
    
    if "性别占比" in analysis_results:
        logger.info("\n【性别占比】")
        for gender, ratio in analysis_results["性别占比"].items():
            logger.info(f"  {gender}: {ratio:.2f}%")
    
    if "费用与住院天数相关性" in analysis_results:
        logger.info("\n【费用与住院天数相关性】")
        logger.info(f"  相关系数: {analysis_results['费用与住院天数相关性']}")
    
    if "科室统计" in analysis_results:
        logger.info("\n【科室就诊量排名】")
        dept_visits = analysis_results["科室统计"]["就诊量"]
        sorted_depts = sorted(dept_visits.items(), key=lambda x: x[1], reverse=True)
        for dept, visits in sorted_depts[:5]:
            logger.info(f"  {dept}: {int(visits)} 人次")
    
    if "疾病治愈率" in analysis_results:
        logger.info("\n【疾病治愈率TOP5】")
        cure_rates = analysis_results["疾病治愈率"]["治愈率(%)"]
        sorted_diseases = sorted(cure_rates.items(), key=lambda x: x[1], reverse=True)
        for disease, rate in sorted_diseases[:5]:
            logger.info(f"  {disease}: {rate:.2f}%")
    
    logger.info("\n" + "=" * 60)


def main() -> int:
    """
    主函数入口
    
    Returns:
        int: 退出码，0表示成功，非0表示失败
    """
    args = parse_args()
    
    try:
        config = load_config(args.config)
        
        log_config = config.get("output", {})
        log_dir = log_config.get("log_dir", "logs")
        log_file = log_config.get("log_file", "medical_analysis.log")
        setup_logger(log_dir=log_dir, log_file=log_file)
        
        logger = get_logger()
        logger.info("医院患者就诊数据分析系统启动")
        
        n_records = args.records
        if n_records is None:
            n_records = config.get("data_generation", {}).get("n_records", 20000)
        
        random_seed = args.seed
        if random_seed is None:
            random_seed = config.get("data_generation", {}).get("random_seed", 42)
        
        logger.info(f"配置参数: 记录数={n_records}, 随机种子={random_seed}")
        
        generator = MedicalDataGenerator(
            n_records=n_records,
            random_seed=random_seed,
            config=config
        )
        df = generator.run()
        
        cleaner = MedicalDataCleaner(df, config=config)
        df_cleaned = cleaner.run()
        
        cleaning_report = cleaner.get_cleaning_report()
        logger.info("清洗报告:")
        for key, value in cleaning_report.items():
            logger.info(f"  {key}: {value}")
        
        analyzer = MedicalDataAnalyzer(df_cleaned, config=config)
        analysis_results = analyzer.run()
        
        print_analysis_report(analysis_results)
        
        visualizer = MedicalDataVisualizer(
            df_cleaned,
            analysis_results,
            config=config
        )
        visualizer.run(show=not args.no_show)
        
        output_path = args.output
        if output_path is None:
            output_path = config.get("output", {}).get("csv_filename", "medical_data_cleaned.csv")
        
        save_csv(df_cleaned, output_path)
        
        logger.info("分析完成！")
        logger.info(f"- 清洗后数据: {output_path}")
        logger.info(f"- 可视化图表: {config.get('output', {}).get('chart_filename', 'medical_analysis_charts.png')}")
        
        return 0
        
    except MedicalAnalysisError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"未知错误: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
