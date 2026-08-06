import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import koreanize_matplotlib
import numpy as np

# 1. 데이터 불러오기 & 확인
df = pd.read_csv("HR Data.csv", encoding="utf-8-sig")

print(df.shape) # output: (1470, 23) → 1470행, 23열
print(df.isnull().sum().sum()) # output: 0 → 결측치가 없다.

columns = df.columns

for column in columns:
    column_series= df[column]
    # print(column)
    # print(column_series.unique())
    print(column_series.value_counts())
    print("=" * 40)
# → 직원수, 18세이상은 값이 하나이므로 의미가 없어 보인다.

print(df.describe().T)
# → numerical columns 중 이상치가 존재하는 것은 없어 보인다.

# 2. 분석 대상 열 선정
# 직원을 특정하여 분석할 일은 없으므로 직원ID도 의미는 없다.
# 직원ID, 직원수, 18세이상을 제외한 데이터프레임을 생성한다.
df_copy = df.drop(["직원ID", "직원수", "18세이상"], axis=1)
print(df_copy.shape) # output: (1470, 20)
print(df_copy.columns.tolist())

# 3. 분석용 파생 변수 생성
df_copy['퇴직'] = df_copy['퇴직여부'].map({'No': 0, 'Yes': 1}).astype('int8')

# 연령대 생성
df_copy['연령대'] = pd.cut(
    df_copy['나이'],
    bins=[0, 29, 39, 49, 59, 100],
    labels=['20대 이하', '30대', '40대', '50대', '60대 이상']
)

# 근속구간 생성
df_copy['근속구간'] = pd.cut(
    df_copy['근속연수'], bins=[-1, 2, 5, 10, np.inf],
    labels=["2년 이하", "3~5년", "6~10년", "11년 이상"]
)

# 월급여구간 생성
df_copy['월급여구간'] = pd.qcut(
    df_copy['월급여'], q=4,
    labels=["하위 25%", "25%~50%", "50%~75%", "상위 25%"]
)

print(df_copy[['근속연수', '근속구간', '월급여', '월급여구간']].head())

print(df_copy.shape) # output: (1470, 24) → 1470행, 24열
print(df_copy.isnull().sum().sum()) # output: 0 → 결측치가 없다.

def get_group_summary(data, target_column):
    result = data.groupby(target_column, observed=True).agg(
        직원수=('퇴직', 'size'),
        퇴직자수=('퇴직', 'sum'),
        퇴직률=('퇴직', lambda x: round(x.mean() * 100.0, 1)))
    result = result.reset_index().sort_values('퇴직률', ascending=False)
    return result

# 4. 대시보드 구현
# 4-1. 사이드바 필터
st.sidebar.title("조회 조건")

genders = df_copy["성별"].unique().tolist()
genders.insert(0, "전체")

selected_gender = st.sidebar.selectbox("성별을 선택하세요.", genders)

if selected_gender != "전체":
    result = df_copy[df_copy["성별"] == selected_gender]
else:
    result = df_copy

# 4-2. 출력용 데이터 준비
# marital_result = get_group_summary(result, '결혼여부')
# gender_result = get_group_summary(result, '성별')
department_result = get_group_summary(result, '부서')
age_range_result = get_group_summary(result, '연령대')
tenure_result = get_group_summary(result, '근속구간')
overtime_result = get_group_summary(result, '야근정도')
travel_result = get_group_summary(result, '출장빈도')
income_result = get_group_summary(result, '월급여구간')

total_headcount = len(result)

print(f"전체 직원 수: {total_headcount}") # output: 1470

employee_separations = result['퇴직'].sum()

print(f"퇴직자 수: {employee_separations}") # output: 237

overall_turnover_rate = round(result['퇴직'].mean() * 100.0, 1)

print(f"전체 퇴직률(%): {overall_turnover_rate}") # output: 16.1

# 4-3. 본문

st.title(f"퇴직 현황 (성별: {selected_gender})")

# st.metric(label, value, delta) 지표의 이름, 현재 값, 이전 값과 비교한 증감 값
col1, col2, col3 = st.columns(3)
col1.metric(label="전체 직원 수", value=f"{total_headcount:,}명", delta="")
col2.metric(label="퇴직자 수", value=f"{employee_separations:,}명", delta="")
col3.metric(label="전체 퇴직률", value=f"{overall_turnover_rate:.1f}%", delta="")

precent_formatter = mtick.PercentFormatter()

graph_col1, graph_col2 = st.columns(2)

graph_col1.subheader("부서별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=department_result, x="부서", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("부서")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
graph_col1.pyplot(fig)

graph_col2.subheader("연령대별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=age_range_result, x="연령대", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("연령대")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
graph_col2.pyplot(fig)

st.subheader("근속 구간별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=tenure_result, x="근속구간", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("근속 구간")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
st.pyplot(fig)

st.subheader("야근 여부별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=overtime_result, x="야근정도", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("근속 구간")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
st.pyplot(fig)

st.subheader("출장 빈도별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=travel_result, x="출장빈도", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("출장 빈도")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
st.pyplot(fig)

st.subheader("월급 구간별 퇴직률")
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=income_result, x="월급여구간", y="퇴직률", ax=ax)
ax.axhline(overall_turnover_rate, color='red', linestyle='--')
ax.set_xlabel("월급 구간")
ax.yaxis.set_major_formatter(precent_formatter)
ax.set_ylabel("퇴직률")
st.pyplot(fig)

st.caption("GitHub과 Streamlit Cloud를 이용하여 배포하였습니다.")