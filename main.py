"""
Main entry point for Medical Patient Visit Analysis System.
Orchestrates the complete pipeline: data generation -> cleaning -> analysis -> visualization.
"""

from typing import Dict, Any
import sys
import traceback

from modules import (
    MedicalDataGenerator,
    MedicalDataCleaner,
    MedicalDataAnalyzer,
    MedicalDataVisualizer
)
from utils import (
    setup_logger,
    save_dataframe_to_csv,
    MedicalAnalysisError
)


def print_analysis_report(analysis_results: Dict[str, Any]) -> None:
    """
    Print formatted analysis report to console.

    Args:
        analysis_results: Dictionary containing all analysis results
    """
    print("\n" + "=" * 60)
    print("医院患者就诊数据分析报告".center(60))
    print("=" * 60)

    print("\n【一、患者基本特征】")
    print("\n1. 年龄分布统计：")
    age_dist = analysis_results.get("年龄分布", {})
    for key, value in age_dist.items():
        print(f"   {key}: {value:.2f}")

    print("\n2. 年龄段分布：")
    age_group = analysis_results.get("年龄段分布", {})
    for key, value in age_group.items():
        print(f"   {key}: {value}人")

    print("\n3. 性别占比：")
    gender_ratio = analysis_results.get("性别占比", {})
    for key, value in gender_ratio.items():
        print(f"   {key}: {value:.2f}%")

    print("\n【二、科室统计分析】")
    dept_stats = analysis_results.get("科室统计", {})
    if dept_stats:
        print(f"{'科室':<10} {'就诊量':<10} {'平均费用':<12} {'平均住院天数':<10}")
        print("-" * 50)
        for dept in dept_stats.get("就诊量", {}).keys():
            visit = dept_stats["就诊量"].get(dept, 0)
            cost = dept_stats["平均费用"].get(dept, 0)
            days = dept_stats["平均住院天数"].get(dept, 0)
            print(f"{dept:<10} {visit:<10} {cost:<12.2f} {days:<10.2f}")

    print("\n【三、疾病治愈率对比】")
    cure_rates = analysis_results.get("疾病治愈率", {})
    if cure_rates:
        print(f"{'疾病':<12} {'就诊量':<10} {'治愈率(%)':<10}")
        print("-" * 35)
        diseases = list(cure_rates.get("就诊量", {}).keys())[:10]
        for disease in diseases:
            visit = cure_rates["就诊量"].get(disease, 0)
            rate = cure_rates["治愈率(%)"].get(disease, 0)
            print(f"{disease:<12} {visit:<10} {rate:<10.2f}")

    print("\n【四、相关性分析】")
    correlation = analysis_results.get("费用与住院天数相关性", 0)
    print(f"   治疗费用与住院天数相关系数: {correlation}")
    if correlation > 0.5:
        print("   结论: 强正相关，住院天数越长，治疗费用越高")
    elif correlation > 0.3:
        print("   结论: 中等正相关")
    else:
        print("   结论: 弱相关")

    print("\n" + "=" * 60)


def main() -> int:
    """
    Main execution pipeline.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    logger = setup_logger()

    print("=" * 60)
    print("医院患者就诊数据分析系统".center(60))
    print("=" * 60)

    try:
        logger.info("Starting medical analysis pipeline")

        logger.info("Step 1/5: Generating medical data")
        generator = MedicalDataGenerator(n_records=20000, random_seed=42)
        raw_df = generator.run()

        logger.info("Step 2/5: Cleaning medical data")
        cleaner = MedicalDataCleaner(raw_df)
        clean_df = cleaner.run()

        logger.info("Step 3/5: Analyzing medical data")
        analyzer = MedicalDataAnalyzer(clean_df)
        analysis_results = analyzer.run()

        logger.info("Step 4/5: Printing analysis report")
        print_analysis_report(analysis_results)

        logger.info("Step 5/5: Generating visualization charts")
        visualizer = MedicalDataVisualizer(clean_df, analysis_results)
        visualizer.run("medical_analysis_charts.png")

        save_dataframe_to_csv(clean_df, "medical_data_cleaned.csv")
        logger.info("Cleaned data saved to medical_data_cleaned.csv")

        print("\n" + "=" * 60)
        print("分析完成！".center(60))
        print("=" * 60)

        logger.info("Medical analysis pipeline completed successfully")
        return 0

    except MedicalAnalysisError as e:
        logger.error(f"Analysis pipeline failed: {str(e)}")
        print(f"\n错误: {str(e)}", file=sys.stderr)
        return 1

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        logger.error(traceback.format_exc())
        print(f"\n意外错误: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
