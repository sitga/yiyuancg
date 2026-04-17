"""
医院患者就诊数据分析系统
功能：数据生成、数据清洗、统计分析、可视化
技术栈：Python + Pandas + Matplotlib
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import random
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


class MedicalDataGenerator:
    """医疗数据生成器"""
    
    def __init__(self, n_records=20000, random_seed=42):
        self.n_records = n_records
        self.random_seed = random_seed
        np.random.seed(random_seed)
        random.seed(random_seed)
        
        # 定义数据字典
        self.departments = ['内科', '外科', '妇产科', '儿科', '骨科', '神经内科', '心血管科', '肿瘤科']
        self.diseases = {
            '内科': ['高血压', '糖尿病', '肺炎', '胃炎', '支气管炎'],
            '外科': ['阑尾炎', '胆囊炎', '骨折', '创伤', '疝气'],
            '妇产科': ['妊娠高血压', '产后出血', '子宫肌瘤', '卵巢囊肿', '早产'],
            '儿科': ['小儿肺炎', '腹泻', '发热', '哮喘', '手足口病'],
            '骨科': ['腰椎间盘突出', '关节炎', '骨质疏松', '脊柱侧弯', '股骨头坏死'],
            '神经内科': ['脑梗塞', '癫痫', '帕金森', '偏头痛', '神经衰弱'],
            '心血管科': ['冠心病', '心律失常', '心力衰竭', '心肌炎', '动脉硬化'],
            '肿瘤科': ['肺癌', '胃癌', '乳腺癌', '结肠癌', '肝癌']
        }
        self.genders = ['男', '女']
        self.cure_statuses = ['治愈', '好转', '未愈', '死亡']
        
    def generate_data(self):
        """生成模拟就诊数据"""
        print("正在生成模拟数据...")
        
        data = []
        start_date = datetime(2023, 4, 1)
        end_date = datetime(2024, 3, 31)
        date_range = (end_date - start_date).days
        
        for i in range(self.n_records):
            # 患者ID
            patient_id = f"P{str(i+1).zfill(6)}"
            
            # 年龄：根据科室调整年龄分布
            department = np.random.choice(self.departments, p=[0.18, 0.15, 0.12, 0.10, 0.12, 0.13, 0.12, 0.08])
            if department == '儿科':
                age = int(np.random.normal(8, 5))
                age = max(0, min(14, age))
            elif department == '妇产科':
                age = int(np.random.normal(32, 8))
                age = max(18, min(50, age))
            elif department in ['心血管科', '肿瘤科']:
                age = int(np.random.normal(65, 12))
                age = max(40, min(95, age))
            else:
                age = int(np.random.normal(45, 18))
                age = max(0, min(100, age))
            
            # 性别
            if department == '妇产科':
                gender = '女'
            elif department == '儿科':
                gender = np.random.choice(['男', '女'], p=[0.55, 0.45])
            else:
                gender = np.random.choice(['男', '女'], p=[0.52, 0.48])
            
            # 疾病诊断
            disease = np.random.choice(self.diseases[department])
            
            # 就诊日期
            visit_date = start_date + timedelta(days=random.randint(0, date_range))
            
            # 住院天数：根据疾病严重程度
            if disease in ['肺癌', '胃癌', '肝癌', '脑梗塞', '冠心病']:
                hospital_days = int(np.random.exponential(15)) + 5
            elif disease in ['骨折', '阑尾炎', '胆囊炎']:
                hospital_days = int(np.random.exponential(8)) + 3
            else:
                hospital_days = int(np.random.exponential(5)) + 1
            hospital_days = min(hospital_days, 180)  # 限制最大住院天数
            
            # 治疗费用：与住院天数和疾病相关
            base_cost = 2000
            if disease in ['肺癌', '胃癌', '肝癌']:
                base_cost = 50000
            elif disease in ['脑梗塞', '冠心病', '骨折']:
                base_cost = 20000
            elif disease in ['阑尾炎', '胆囊炎']:
                base_cost = 15000
            
            treatment_cost = base_cost + hospital_days * np.random.normal(2000, 500) + np.random.normal(0, 3000)
            treatment_cost = max(500, treatment_cost)
            
            # 治愈状态：与疾病和住院天数相关
            if disease in ['肺癌', '胃癌', '肝癌', '帕金森']:
                cure_status = np.random.choice(self.cure_statuses, p=[0.15, 0.40, 0.35, 0.10])
            elif hospital_days > 30:
                cure_status = np.random.choice(self.cure_statuses, p=[0.50, 0.35, 0.13, 0.02])
            else:
                cure_status = np.random.choice(self.cure_statuses, p=[0.70, 0.25, 0.04, 0.01])
            
            data.append({
                '患者ID': patient_id,
                '年龄': age,
                '性别': gender,
                '就诊科室': department,
                '疾病诊断': disease,
                '治疗费用': round(treatment_cost, 2),
                '住院天数': hospital_days,
                '治愈状态': cure_status,
                '就诊日期': visit_date
            })
        
        df = pd.DataFrame(data)
        
        # 人为添加一些异常数据用于测试清洗功能
        self._add_anomalies(df)
        
        print(f"数据生成完成，共 {len(df)} 条记录")
        return df
    
    def _add_anomalies(self, df):
        """添加异常数据用于测试清洗功能"""
        n_anomalies = int(len(df) * 0.02)  # 2%的异常数据
        
        # 添加缺失值
        missing_indices = np.random.choice(df.index, size=n_anomalies//4, replace=False)
        df.loc[missing_indices[:len(missing_indices)//3], '年龄'] = np.nan
        df.loc[missing_indices[len(missing_indices)//3:2*len(missing_indices)//3], '治疗费用'] = np.nan
        df.loc[missing_indices[2*len(missing_indices)//3:], '治愈状态'] = np.nan
        
        # 添加异常值
        outlier_indices = np.random.choice(df.index, size=n_anomalies//4, replace=False)
        df.loc[outlier_indices, '住院天数'] = np.random.choice([400, 500, 600], size=len(outlier_indices))
        
        # 添加逻辑错误
        logic_error_indices = np.random.choice(df.index, size=n_anomalies//4, replace=False)
        for idx in logic_error_indices:
            if df.loc[idx, '住院天数'] < 3:
                df.loc[idx, '治愈状态'] = '死亡'  # 住院天数太少却标记为死亡
        
        # 添加极端治疗费用
        extreme_cost_indices = np.random.choice(df.index, size=n_anomalies//4, replace=False)
        df.loc[extreme_cost_indices, '治疗费用'] = np.random.choice([0.01, 999999], size=len(extreme_cost_indices))


class MedicalDataCleaner:
    """医疗数据清洗器"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.cleaning_report = {}
        
    def clean(self):
        """执行数据清洗"""
        print("\n开始数据清洗...")
        original_count = len(self.df)
        
        # 1. 处理缺失值
        self._handle_missing_values()
        
        # 2. 处理异常值
        self._handle_outliers()
        
        # 3. 处理逻辑错误
        self._handle_logical_errors()
        
        # 4. 数据类型转换
        self._convert_data_types()
        
        final_count = len(self.df)
        self.cleaning_report['删除记录数'] = original_count - final_count
        self.cleaning_report['剩余记录数'] = final_count
        
        print(f"数据清洗完成，删除 {original_count - final_count} 条异常记录")
        print(f"剩余 {final_count} 条有效记录")
        
        return self.df
    
    def _handle_missing_values(self):
        """处理缺失值"""
        missing_before = self.df.isnull().sum().sum()
        
        # 删除关键字段缺失的记录
        self.df = self.df.dropna(subset=['患者ID', '就诊科室', '疾病诊断'])
        
        # 年龄缺失：用同科室的中位数填充
        for dept in self.df['就诊科室'].unique():
            mask = (self.df['就诊科室'] == dept) & (self.df['年龄'].isnull())
            if mask.sum() > 0:
                median_age = self.df[self.df['就诊科室'] == dept]['年龄'].median()
                self.df.loc[mask, '年龄'] = median_age
        
        # 治疗费用缺失：用同疾病的均值填充
        for disease in self.df['疾病诊断'].unique():
            mask = (self.df['疾病诊断'] == disease) & (self.df['治疗费用'].isnull())
            if mask.sum() > 0:
                mean_cost = self.df[self.df['疾病诊断'] == disease]['治疗费用'].mean()
                self.df.loc[mask, '治疗费用'] = mean_cost
        
        # 治愈状态缺失：根据住院天数推断
        status_mask = self.df['治愈状态'].isnull()
        for idx in self.df[status_mask].index:
            days = self.df.loc[idx, '住院天数']
            if days < 5:
                self.df.loc[idx, '治愈状态'] = '治愈'
            elif days < 15:
                self.df.loc[idx, '治愈状态'] = '好转'
            else:
                self.df.loc[idx, '治愈状态'] = '未愈'
        
        self.cleaning_report['缺失值处理'] = f"处理前缺失值: {missing_before}"
    
    def _handle_outliers(self):
        """处理异常值"""
        outlier_count = 0
        
        # 住院天数异常 (>365天)
        invalid_days = self.df['住院天数'] > 365
        outlier_count += invalid_days.sum()
        self.df = self.df[~invalid_days]
        
        # 治疗费用异常 (<100或>500000)
        invalid_cost = (self.df['治疗费用'] < 100) | (self.df['治疗费用'] > 500000)
        outlier_count += invalid_cost.sum()
        self.df = self.df[~invalid_cost]
        
        # 年龄异常 (<0或>120)
        invalid_age = (self.df['年龄'] < 0) | (self.df['年龄'] > 120)
        outlier_count += invalid_age.sum()
        self.df = self.df[~invalid_age]
        
        self.cleaning_report['异常值处理'] = f"删除异常记录: {outlier_count}"
    
    def _handle_logical_errors(self):
        """处理逻辑错误"""
        logic_error_count = 0
        
        # 治愈状态与住院天数不符
        # 死亡但住院天数<3天
        death_short_stay = (self.df['治愈状态'] == '死亡') & (self.df['住院天数'] < 3)
        logic_error_count += death_short_stay.sum()
        self.df.loc[death_short_stay, '治愈状态'] = '未愈'
        
        # 治愈但住院天数>60天（不太合理）
        cured_long_stay = (self.df['治愈状态'] == '治愈') & (self.df['住院天数'] > 60)
        self.df.loc[cured_long_stay, '治愈状态'] = '好转'
        
        self.cleaning_report['逻辑错误处理'] = f"修正逻辑错误: {logic_error_count}"
    
    def _convert_data_types(self):
        """转换数据类型"""
        self.df['年龄'] = self.df['年龄'].astype(int)
        self.df['住院天数'] = self.df['住院天数'].astype(int)
        self.df['就诊日期'] = pd.to_datetime(self.df['就诊日期'])
        self.df['月份'] = self.df['就诊日期'].dt.to_period('M').astype(str)


class MedicalDataAnalyzer:
    """医疗数据分析器"""
    
    def __init__(self, df):
        self.df = df
        self.analysis_results = {}
        
    def analyze(self):
        """执行统计分析"""
        print("\n开始统计分析...")
        
        # 1. 患者年龄分布
        self._analyze_age_distribution()
        
        # 2. 性别占比
        self._analyze_gender_ratio()
        
        # 3. 科室统计
        self._analyze_departments()
        
        # 4. 疾病治愈率
        self._analyze_cure_rates()
        
        # 5. 费用与住院天数相关性
        self._analyze_correlation()
        
        # 6. 月度趋势
        self._analyze_monthly_trends()
        
        print("统计分析完成")
        return self.analysis_results
    
    def _analyze_age_distribution(self):
        """分析年龄分布"""
        age_stats = {
            '平均年龄': self.df['年龄'].mean(),
            '中位年龄': self.df['年龄'].median(),
            '年龄标准差': self.df['年龄'].std(),
            '最小年龄': self.df['年龄'].min(),
            '最大年龄': self.df['年龄'].max()
        }
        self.analysis_results['年龄分布'] = age_stats
        
        # 年龄段分布
        bins = [0, 18, 35, 50, 65, 100]
        labels = ['0-17岁', '18-34岁', '35-49岁', '50-64岁', '65岁以上']
        self.df['年龄段'] = pd.cut(self.df['年龄'], bins=bins, labels=labels, right=False)
        age_group_dist = self.df['年龄段'].value_counts().sort_index()
        self.analysis_results['年龄段分布'] = age_group_dist.to_dict()
    
    def _analyze_gender_ratio(self):
        """分析性别占比"""
        gender_ratio = self.df['性别'].value_counts(normalize=True) * 100
        self.analysis_results['性别占比'] = gender_ratio.to_dict()
    
    def _analyze_departments(self):
        """分析科室统计"""
        dept_stats = self.df.groupby('就诊科室').agg({
            '患者ID': 'count',
            '治疗费用': ['mean', 'median', 'std'],
            '住院天数': 'mean'
        }).round(2)
        dept_stats.columns = ['就诊量', '平均费用', '费用中位数', '费用标准差', '平均住院天数']
        dept_stats = dept_stats.sort_values('就诊量', ascending=False)
        self.analysis_results['科室统计'] = dept_stats.to_dict()
    
    def _analyze_cure_rates(self):
        """分析疾病治愈率"""
        disease_cure = self.df.groupby('疾病诊断').agg({
            '患者ID': 'count',
            '治愈状态': lambda x: (x == '治愈').sum() / len(x) * 100
        }).round(2)
        disease_cure.columns = ['就诊量', '治愈率(%)']
        disease_cure = disease_cure.sort_values('治愈率(%)', ascending=False)
        self.analysis_results['疾病治愈率'] = disease_cure.to_dict()
    
    def _analyze_correlation(self):
        """分析费用与住院天数相关性"""
        correlation = self.df['治疗费用'].corr(self.df['住院天数'])
        self.analysis_results['费用与住院天数相关性'] = round(correlation, 4)
    
    def _analyze_monthly_trends(self):
        """分析月度趋势"""
        monthly_stats = self.df.groupby('月份').agg({
            '患者ID': 'count',
            '住院天数': 'mean'
        }).round(2)
        monthly_stats.columns = ['就诊量', '平均住院天数']
        self.analysis_results['月度趋势'] = monthly_stats.to_dict()


class MedicalDataVisualizer:
    """医疗数据可视化器"""
    
    def __init__(self, df, analysis_results):
        self.df = df
        self.analysis_results = analysis_results
        self.colors = {
            'primary': '#2E86AB',
            'secondary': '#A23B72',
            'accent': '#F18F01',
            'success': '#C73E1D',
            'neutral': '#6B7280'
        }
        
    def visualize(self):
        """生成所有可视化图表"""
        print("\n开始生成可视化图表...")
        
        # 创建大图
        fig = plt.figure(figsize=(20, 16))
        
        # 1. 年龄分布直方图（按性别分组）
        self._plot_age_distribution(fig, 221)
        
        # 2. 科室治疗费用箱线图
        self._plot_cost_boxplot(fig, 222)
        
        # 3. 月度就诊量与住院天数双趋势折线图
        self._plot_monthly_trends(fig, 223)
        
        # 4. 疾病多维对比雷达图
        self._plot_disease_radar(fig, 224)
        
        plt.tight_layout(pad=3.0)
        plt.savefig('medical_analysis_charts.png', dpi=150, bbox_inches='tight', 
                    facecolor='white', edgecolor='none')
        print("图表已保存至 medical_analysis_charts.png")
        plt.show()
    
    def _plot_age_distribution(self, fig, position):
        """绘制年龄分布直方图（按性别分组）"""
        ax = fig.add_subplot(position)
        
        male_ages = self.df[self.df['性别'] == '男']['年龄']
        female_ages = self.df[self.df['性别'] == '女']['年龄']
        
        bins = np.arange(0, 101, 5)
        ax.hist([male_ages, female_ages], bins=bins, alpha=0.7, 
                label=['男', '女'], color=[self.colors['primary'], self.colors['secondary']],
                edgecolor='white', linewidth=0.5)
        
        ax.set_xlabel('年龄', fontsize=11, fontweight='bold')
        ax.set_ylabel('患者人数', fontsize=11, fontweight='bold')
        ax.set_title('患者年龄分布（按性别分组）', fontsize=13, fontweight='bold', pad=15)
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_xlim(0, 100)
        
        # 添加统计信息
        ax.text(0.02, 0.98, f'男性: {len(male_ages)}人\n女性: {len(female_ages)}人',
                transform=ax.transAxes, fontsize=9, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    def _plot_cost_boxplot(self, fig, position):
        """绘制科室治疗费用箱线图"""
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
        bp = ax.boxplot(dept_costs, labels=dept_labels, patch_artist=True,
                        showmeans=True, meanline=True)
        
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
                ax.scatter([i+1] * len(outliers), outliers, 
                          color='red', s=10, alpha=0.5, zorder=3)
        
        ax.set_ylabel('治疗费用（元）', fontsize=11, fontweight='bold')
        ax.set_title('各科室治疗费用分布（箱线图）', fontsize=13, fontweight='bold', pad=15)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/10000:.0f}万'))
    
    def _plot_monthly_trends(self, fig, position):
        """绘制月度就诊量与住院天数双趋势折线图"""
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
        ax1.set_ylabel('就诊量（人次）', color=color1, fontsize=11, fontweight='bold')
        line1 = ax1.plot(x, monthly_data['患者ID'], color=color1, linewidth=2.5, 
                        marker='o', markersize=6, label='就诊量')
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.set_xticks(x[::2])  # 每隔一个月显示
        ax1.set_xticklabels([m for i, m in enumerate(months) if i % 2 == 0], rotation=45)
        ax1.grid(alpha=0.3, linestyle='--')
        
        # 次Y轴：平均住院天数
        ax2 = ax1.twinx()
        color2 = self.colors['accent']
        ax2.set_ylabel('平均住院天数（天）', color=color2, fontsize=11, fontweight='bold')
        line2 = ax2.plot(x, monthly_data['住院天数'], color=color2, linewidth=2.5, 
                        marker='s', markersize=6, linestyle='--', label='平均住院天数')
        ax2.tick_params(axis='y', labelcolor=color2)
        
        # 合并图例
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left', fontsize=10)
        
        ax1.set_title('月度就诊量与平均住院天数趋势', fontsize=13, fontweight='bold', pad=15)
    
    def _plot_disease_radar(self, fig, position):
        """绘制疾病多维对比雷达图"""
        ax = fig.add_subplot(position, projection='polar')
        
        # 选择就诊量前6的疾病
        top_diseases = self.df['疾病诊断'].value_counts().head(6).index.tolist()
        
        # 计算各疾病的指标
        disease_metrics = []
        for disease in top_diseases:
            disease_df = self.df[self.df['疾病诊断'] == disease]
            
            # 指标1: 就诊量（归一化）
            visit_count = len(disease_df)
            
            # 指标2: 平均费用（归一化）
            avg_cost = disease_df['治疗费用'].mean()
            
            # 指标3: 治愈率（归一化）
            cure_rate = (disease_df['治愈状态'] == '治愈').mean() * 100
            
            # 指标4: 平均住院天数（归一化）
            avg_days = disease_df['住院天数'].mean()
            
            disease_metrics.append({
                'disease': disease,
                '就诊量': visit_count,
                '平均费用': avg_cost,
                '治愈率': cure_rate,
                '平均住院天数': avg_days
            })
        
        # 归一化处理
        metrics_df = pd.DataFrame(disease_metrics)
        for col in ['就诊量', '平均费用', '治愈率', '平均住院天数']:
            metrics_df[col] = (metrics_df[col] - metrics_df[col].min()) / (metrics_df[col].max() - metrics_df[col].min()) * 100
        
        # 绘制雷达图
        categories = ['就诊量', '平均费用', '治愈率', '平均住院天数']
        N = len(categories)
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]  # 闭合
        
        colors_list = [self.colors['primary'], self.colors['secondary'], 
                      self.colors['accent'], self.colors['success'], 
                      '#8E44AD', '#16A085']
        
        for i, row in metrics_df.iterrows():
            values = row[categories].tolist()
            values += values[:1]  # 闭合
            
            ax.plot(angles, values, 'o-', linewidth=2, label=row['disease'], 
                   color=colors_list[i % len(colors_list)])
            ax.fill(angles, values, alpha=0.1, color=colors_list[i % len(colors_list)])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=10)
        ax.set_ylim(0, 100)
        ax.set_title('主要疾病多维对比雷达图', fontsize=13, fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=9)
        ax.grid(True)


def print_analysis_report(analysis_results):
    """打印分析报告"""
    print("\n" + "="*60)
    print("医院患者就诊数据分析报告".center(60))
    print("="*60)
    
    print("\n【一、患者基本特征】")
    print("\n1. 年龄分布统计：")
    age_dist = analysis_results.get('年龄分布', {})
    for key, value in age_dist.items():
        print(f"   {key}: {value:.2f}")
    
    print("\n2. 年龄段分布：")
    age_group = analysis_results.get('年龄段分布', {})
    for key, value in age_group.items():
        print(f"   {key}: {value}人")
    
    print("\n3. 性别占比：")
    gender_ratio = analysis_results.get('性别占比', {})
    for key, value in gender_ratio.items():
        print(f"   {key}: {value:.2f}%")
    
    print("\n【二、科室统计分析】")
    dept_stats = analysis_results.get('科室统计', {})
    if dept_stats:
        print(f"{'科室':<10} {'就诊量':<10} {'平均费用':<12} {'平均住院天数':<10}")
        print("-" * 50)
        for dept in dept_stats.get('就诊量', {}).keys():
            visit = dept_stats['就诊量'].get(dept, 0)
            cost = dept_stats['平均费用'].get(dept, 0)
            days = dept_stats['平均住院天数'].get(dept, 0)
            print(f"{dept:<10} {visit:<10} {cost:<12.2f} {days:<10.2f}")
    
    print("\n【三、疾病治愈率对比】")
    cure_rates = analysis_results.get('疾病治愈率', {})
    if cure_rates:
        print(f"{'疾病':<12} {'就诊量':<10} {'治愈率(%)':<10}")
        print("-" * 35)
        diseases = list(cure_rates.get('就诊量', {}).keys())[:10]  # 显示前10个
        for disease in diseases:
            visit = cure_rates['就诊量'].get(disease, 0)
            rate = cure_rates['治愈率(%)'].get(disease, 0)
            print(f"{disease:<12} {visit:<10} {rate:<10.2f}")
    
    print("\n【四、相关性分析】")
    correlation = analysis_results.get('费用与住院天数相关性', 0)
    print(f"   治疗费用与住院天数相关系数: {correlation}")
    if correlation > 0.5:
        print("   结论: 强正相关，住院天数越长，治疗费用越高")
    elif correlation > 0.3:
        print("   结论: 中等正相关")
    else:
        print("   结论: 弱相关")
    
    print("\n" + "="*60)


def main():
    """主程序"""
    print("="*60)
    print("医院患者就诊数据分析系统".center(60))
    print("="*60)
    
    # 1. 生成数据
    generator = MedicalDataGenerator(n_records=20000, random_seed=42)
    raw_df = generator.generate_data()
    
    # 2. 数据清洗
    cleaner = MedicalDataCleaner(raw_df)
    clean_df = cleaner.clean()
    
    # 3. 统计分析
    analyzer = MedicalDataAnalyzer(clean_df)
    analysis_results = analyzer.analyze()
    
    # 4. 打印分析报告
    print_analysis_report(analysis_results)
    
    # 5. 可视化
    visualizer = MedicalDataVisualizer(clean_df, analysis_results)
    visualizer.visualize()
    
    # 6. 保存清洗后的数据
    clean_df.to_csv('medical_data_cleaned.csv', index=False, encoding='utf-8-sig')
    print("\n清洗后的数据已保存至 medical_data_cleaned.csv")
    
    print("\n" + "="*60)
    print("分析完成！".center(60))
    print("="*60)


if __name__ == "__main__":
    main()
