import pandas as pd  # 표 형태의 데이터를 쉽게 다루는 pandas 라이브러리를 가져옵니다.

csv_file = "starbucks.csv"  # 같은 폴더에 있는 데이터 파일의 이름을 지정합니다.
df = pd.read_csv(csv_file)  # CSV 파일을 읽어서 데이터프레임으로 저장합니다.

row_count = len(df)  # 데이터프레임에 들어 있는 전체 행의 개수를 계산합니다.
print(f"전체 행 개수: {row_count}")  # 계산한 전체 행 개수를 화면에 출력합니다.

selected_columns = ["product_name", "size", "milk", "calories"]  # 처음 보여줄 네 열의 이름을 지정합니다.
print(df[selected_columns].head())  # 지정한 네 열의 처음 5행을 화면에 출력합니다.

check_columns = ["product_name", "size", "milk", "whip", "calories"]  # 확인할 다섯 열의 이름을 지정합니다.

print("\n각 열의 빈칸 개수")  # 결측치 확인 섹션의 제목을 출력합니다.
print(df[check_columns].isna().sum())  # 다섯 열별로 빈칸 개수를 계산하여 출력합니다.

duplicate_count = df.duplicated(subset=check_columns, keep=False).sum()  # 다섯 열의 값이 모두 같은 행 중 중복 그룹에 속한 전체 행 개수를 계산합니다.
print(f"\n다섯 열의 값이 모두 같은 중복 행 개수: {duplicate_count}")  # 중복 행 개수를 화면에 출력합니다.

print("\nsize 열의 값 목록")  # size 열의 고유 값 섹션 제목을 출력합니다.
print(df["size"].dropna().unique())  # size 열에 있는 빈칸을 제외한 고유 값을 출력합니다.

print("\nmilk 열의 값 목록")  # milk 열의 고유 값 섹션 제목을 출력합니다.
print(df["milk"].dropna().unique())  # milk 열에 있는 빈칸을 제외한 고유 값을 출력합니다.

print("\nwhip 열의 값 목록")  # whip 열의 고유 값 섹션 제목을 출력합니다.
print(df["whip"].dropna().unique())  # whip 열에 있는 빈칸을 제외한 고유 값을 출력합니다.

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

feature_columns = ["product_name", "size", "milk", "whip"]
target_column = "calories"
model_features = df[feature_columns].copy()
model_target = df[target_column].copy()

train_features, test_features, train_target, test_target = train_test_split(
    model_features, model_target, test_size=0.2, random_state=42
)

categorical_columns = ["product_name", "size"]
numeric_columns = ["milk", "whip"]


def create_preprocessor():
    return ColumnTransformer(
        transformers=[
            ("category", OneHotEncoder(handle_unknown="ignore"), categorical_columns),
            ("number", "passthrough", numeric_columns),
        ]
    )


tree_counts = [100, 200]
cross_validation = KFold(n_splits=3, shuffle=True, random_state=42)
tree_comparison = []

for tree_count in tree_counts:
    cross_validation_model = Pipeline(
        steps=[
            ("preprocess", create_preprocessor()),
            ("regressor", RandomForestRegressor(n_estimators=tree_count, random_state=42)),
        ]
    )
    scores = cross_validate(
        cross_validation_model,
        train_features,
        train_target,
        cv=cross_validation,
        scoring={"r2": "r2", "mae": "neg_mean_absolute_error"},
    )
    tree_comparison.append(
        {
            "트리 개수": tree_count,
            "평균 R²": scores["test_r2"].mean(),
            "평균 MAE (kcal)": -scores["test_mae"].mean(),
        }
    )

selected_tree_result = min(tree_comparison, key=lambda result: result["평균 MAE (kcal)"])
selected_tree_count = selected_tree_result["트리 개수"]

print("\n학습 데이터 3겹 교차검증: 랜덤 포레스트 트리 개수 비교")
print(f"{'트리 개수':>12}{'평균 R²':>12}{'평균 MAE (kcal)':>20}")
print("-" * 44)
for result in tree_comparison:
    print(
        f"{result['트리 개수']:>12}"
        f"{result['평균 R²']:>12.4f}"
        f"{result['평균 MAE (kcal)']:>20.2f}"
    )
print(f"선택한 트리 개수 (교차검증 평균 MAE 기준): {selected_tree_count}")

models = [
    (
        f"랜덤 포레스트 회귀 ({selected_tree_count}개)",
        Pipeline(
            steps=[
                ("preprocess", create_preprocessor()),
                ("regressor", RandomForestRegressor(n_estimators=selected_tree_count, random_state=42)),
            ]
        ),
    ),
    (
        "릿지 회귀",
        Pipeline(
            steps=[
                ("preprocess", create_preprocessor()),
                ("regressor", Ridge()),
            ]
        ),
    ),
]

results = []
for model_name, model in models:
    model.fit(train_features, train_target)
    predicted_calories = model.predict(test_features)
    results.append(
        {
            "모델": model_name,
            "R²": r2_score(test_target, predicted_calories),
            "MAE (kcal)": mean_absolute_error(test_target, predicted_calories),
        }
    )

print("\n모델 성능 비교 (같은 학습·평가 데이터)")
print(f"{'모델':<24}{'R²':>10}{'MAE (kcal)':>16}")
print("-" * 50)
for result in results:
    print(
        f"{result['모델']:<24}"
        f"{result['R²']:>10.4f}"
        f"{result['MAE (kcal)']:>16.2f}"
    )
