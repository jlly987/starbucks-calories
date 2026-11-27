import pandas as pd  # pandas를 가져와서 스타벅스 메뉴 데이터를 읽고 조건별로 필터링합니다.
import joblib  # 저장된 칼로리 예측 모델을 불러오는 도구를 가져옵니다.

print("스타벅스 칼로리 예측")  # 프로그램 제목을 한국어로 출력합니다.
print("1. 한 잔 칼로리 예측")  # 기존 한 잔 칼로리 예측 기능을 메뉴에 표시합니다.
print("2. 사이즈별 칼로리 비교")  # 사이즈별 칼로리 비교 기능을 메뉴에 표시합니다.
print("3. 우유 종류별 칼로리 비교")  # 우유 옵션별 칼로리 비교 기능을 메뉴에 표시합니다.

while True:  # 올바른 시작 메뉴 번호를 입력할 때까지 반복합니다.
    mode = input("메뉴 번호를 선택하세요: ").strip()  # 사용할 기능의 번호를 입력받습니다.
    if mode in {"1", "2", "3"}:  # 1번, 2번 또는 3번을 선택했는지 확인합니다.
        break  # 올바른 메뉴 번호이면 입력 반복을 끝냅니다.
    print("1, 2 또는 3을 입력해 주세요.")  # 잘못된 메뉴 번호에 대해 다시 안내합니다.

df = pd.read_csv("starbucks.csv")  # 같은 폴더의 원본 CSV 데이터를 읽습니다.
model = joblib.load("calorie_model.joblib")  # 학습된 칼로리 예측 모델을 불러옵니다.

filtered = df.copy()  # 사용자의 선택에 따라 메뉴를 줄여 나갈 데이터프레임을 만듭니다.

milk_names = {  # 원본 데이터에서 확인한 우유 코드와 한국어 이름을 연결합니다.
    0: "우유 없음",
    1: "무지방 우유",
    2: "저지방 우유 (지방 2%)",
    3: "두유",
    4: "코코넛 밀크",
    5: "전지우유",
}


def get_milk_name(milk_code):  # 숫자 코드를 표시용 한국어 이름으로 바꾸는 함수를 정의합니다.
    return milk_names.get(milk_code, f"우유 코드 {milk_code}")  # 대응표에 없는 값은 코드 번호 그대로 보여줍니다.


def select_option(column_name, korean_name):  # 한 단계의 옵션을 번호로 선택하는 함수를 정의합니다.
    global filtered  # 이 함수에서 필터링 중인 데이터프레임을 변경합니다.

    values = sorted(filtered[column_name].dropna().unique(), key=lambda value: str(value))  # 현재 조건에 맞는 고유 옵션을 정렬해서 가져옵니다.

    if not values:  # 선택 가능한 옵션이 없으면 안내를 출력합니다.
        print("선택 가능한 옵션이 없습니다.")  # 옵션 부족 안내를 표시합니다.
        return None  # 선택 없이 함수를 끝냅니다.

    print(f"\n{korean_name}를 선택하세요.")  # 현재 선택 단계의 안내를 한국어로 출력합니다.
    for number, value in enumerate(values, start=1):  # 번호와 옵션 값을 함께 화면에 보여줍니다.
        display_value = get_milk_name(value) if column_name == "milk" else value  # 우유 코드는 한국어 이름으로 바꾸어 표시합니다.
        print(f"{number}. {display_value}")  # 사용자가 고를 수 있는 번호 메뉴를 출력합니다.

    while True:  # 올바른 번호를 입력할 때까지 다시 묻습니다.
        answer = input("번호 입력: ").strip()  # 사용자에게 번호를 입력받습니다.

        if not answer.isdigit():  # 입력이 숫자가 아니면 안내합니다.
            print("번호를 숫자로 입력해 주세요.")  # 올바른 입력 형식을 안내합니다.
            continue  # 번호를 다시 입력받습니다.

        chosen_number = int(answer)  # 입력한 문자열을 정수로 변환합니다.
        if 1 <= chosen_number <= len(values):  # 선택한 번호가 목록 범위 안에 있는지 확인합니다.
            break  # 올바른 번호를 선택했으면 입력 반복을 종료합니다.

        print("목록에 있는 번호를 입력해 주세요.")  # 범위 밖 번호를 선택했을 때 안내합니다.

    chosen_value = values[chosen_number - 1]  # 번호에 해당하는 실제 옵션 값을 가져옵니다.
    filtered = filtered[filtered[column_name] == chosen_value].copy()  # 앞서 선택한 조건과 일치하는 행만 남깁니다.
    return chosen_value  # 선택한 값을 함수 호출한 곳으로 돌려줍니다.


if mode == "1":  # 한 잔 칼로리 예측 기능을 선택했는지 확인합니다.
    product_name = select_option("product_name", "음료")  # 음료명을 선택합니다.
    size = select_option("size", "사이즈")  # 음료명에 맞는 사이즈를 선택합니다.
    milk = select_option("milk", "우유")  # 앞선 조건에 맞는 우유 옵션을 선택합니다.
    whip = select_option("whip", "휘핑 여부")  # 앞선 조건에 맞는 휘핑 여부를 선택합니다.

    if all(value is not None for value in [product_name, size, milk, whip]):  # 모든 선택이 완료되었는지 확인합니다.
        input_row = pd.DataFrame([{"product_name": product_name, "size": size, "milk": milk, "whip": whip}])  # 선택한 값으로 모델 입력 한 행을 만듭니다.
        predicted_calories = model.predict(input_row)[0]  # 선택한 한 잔의 칼로리를 예측합니다.
        print(f"우유: {get_milk_name(milk)}")  # 선택한 우유의 한국어 이름을 결과에 표시합니다.
        print(f"\n예상 칼로리: {predicted_calories:.1f} kcal")  # 예상 칼로리를 kcal 단위로 출력합니다.
elif mode == "2":  # 사이즈별 칼로리 비교 기능을 선택한 경우 실행합니다.
    product_name = select_option("product_name", "음료")  # 비교할 음료를 선택합니다.
    milk = select_option("milk", "우유")  # 선택한 음료에서 가능한 우유를 선택합니다.
    whip = select_option("whip", "휘핑 여부")  # 선택한 음료와 우유에 가능한 휘핑 여부를 선택합니다.

    if all(value is not None for value in [product_name, milk, whip]):  # 비교 조건을 모두 선택했는지 확인합니다.
        available_sizes = list(pd.unique(filtered["size"].dropna()))  # 선택한 조건에 해당하는 모든 사이즈를 데이터 순서대로 가져옵니다.
        size_order = {"short": 0, "tall": 1, "grande": 2, "venti": 3, "trenta": 4}  # 일반 음료 사이즈의 작은 순서부터 순위를 지정합니다.
        size_positions = {size_name: position for position, size_name in enumerate(available_sizes)}  # 데이터에 있던 사이즈 순서를 기억합니다.
        available_sizes.sort(key=lambda size_name: (size_order.get(str(size_name).lower(), len(size_order)), size_positions[size_name]))  # 알려진 사이즈는 크기순으로, 그 외 사이즈는 원본 순서대로 정렬합니다.

        comparison_rows = pd.DataFrame([{"product_name": product_name, "size": size_name, "milk": milk, "whip": whip} for size_name in available_sizes])  # 선택한 조건으로 각 사이즈의 모델 입력 행을 만듭니다.
        predicted_calories = model.predict(comparison_rows)  # 선택한 모든 사이즈의 칼로리를 한 번에 예측합니다.

        print(f"\n{product_name} ({get_milk_name(milk)})의 사이즈별 예상 칼로리")  # 비교 결과에 선택한 우유 이름을 표시합니다.
        for size_name, calories in zip(available_sizes, predicted_calories):  # 사이즈와 예측값을 순서대로 확인합니다.
            print(f"{size_name}: {calories:.1f} kcal")  # 사이즈별 칼로리를 작은 사이즈부터 출력합니다.
else:  # 우유 종류별 칼로리 비교 기능을 선택한 경우 실행합니다.
    product_name = select_option("product_name", "음료")  # 비교할 음료를 선택합니다.
    size = select_option("size", "사이즈")  # 선택한 음료에서 가능한 사이즈를 선택합니다.
    whip = select_option("whip", "휘핑 여부")  # 선택한 음료와 사이즈에서 가능한 휘핑 여부를 선택합니다.

    if all(value is not None for value in [product_name, size, whip]):  # 비교 조건을 모두 선택했는지 확인합니다.
        available_milks = sorted(filtered["milk"].dropna().unique(), key=lambda value: str(value))  # 선택한 조건에서 가능한 우유 값을 가져옵니다.

        if len(available_milks) == 1:  # 우유 옵션이 하나뿐인지 확인합니다.
            milk_label = get_milk_name(available_milks[0])  # 우유 코드를 한국어 이름으로 변환합니다.
            print(f"\n선택한 조건에서는 우유 옵션이 {milk_label} 하나뿐입니다.")  # 우유 옵션이 하나뿐임을 안내합니다.
        elif len(available_milks) > 1:  # 비교할 우유 옵션이 두 종류 이상인지 확인합니다.
            comparison_rows = pd.DataFrame([{"product_name": product_name, "size": size, "milk": milk, "whip": whip} for milk in available_milks])  # 우유 옵션별 모델 입력 행을 만듭니다.
            predicted_calories = model.predict(comparison_rows)  # 선택한 각 우유 옵션의 칼로리를 예측합니다.

            print(f"\n{product_name} ({size}, 휘핑 {whip})의 우유별 예상 칼로리")  # 비교 결과 제목을 출력합니다.
            print(f"{'우유 옵션':<12}예상 칼로리")  # 결과 표의 열 제목을 출력합니다.
            for milk, calories in zip(available_milks, predicted_calories):  # 우유 옵션과 예측값을 순서대로 확인합니다.
                milk_label = get_milk_name(milk)  # 우유 코드를 한국어 이름으로 변환합니다.
                print(f"{milk_label:<16}{calories:.1f} kcal")  # 우유 옵션과 예상 칼로리를 나란히 출력합니다.
        else:  # 선택 조건에 맞는 우유 값이 없으면 안내합니다.
            print("선택한 조건에서 사용할 수 있는 우유 옵션이 없습니다.")  # 우유 옵션이 없음을 알립니다.
