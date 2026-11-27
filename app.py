import pandas as pd  # pandas를 가져와서 스타벅스 메뉴 데이터를 읽고 조건별로 필터링합니다.
import joblib  # 저장된 칼로리 예측 모델을 불러오는 도구를 가져옵니다.

print("스타벅스 음료 칼로리 예측기")  # 프로그램 시작 안내 제목을 출력합니다.

df = pd.read_csv("starbucks.csv")  # 같은 폴더의 원본 CSV 데이터를 읽습니다.
model = joblib.load("calorie_model.joblib")  # 학습된 칼로리 예측 모델을 불러옵니다.

filtered = df.copy()  # 사용자의 선택에 따라 메뉴를 줄여 나갈 데이터프레임을 만듭니다.
selected = {}  # 사용자가 번호로 선택한 값을 저장할 딕셔너리를 만듭니다.


def select_option(column_name, korean_name):  # 한 단계의 옵션을 번호로 선택하는 함수를 정의합니다.
    global filtered  # 이 함수에서 필터링 중인 데이터프레임을 변경합니다.

    values = sorted(filtered[column_name].dropna().unique(), key=lambda value: str(value))  # 현재 조건에 맞는 고유 옵션을 정렬해서 가져옵니다.

    if not values:  # 선택 가능한 옵션이 없으면 안내를 출력합니다.
        print("선택 가능한 옵션이 없습니다.")  # 옵션 부족 안내를 표시합니다.
        return None  # 선택 없이 함수를 끝냅니다.

    print(f"\n{korean_name}을(를) 선택하세요.")  # 현재 선택 단계의 안내를 한국어로 출력합니다.
    for number, value in enumerate(values, start=1):  # 번호와 옵션 값을 함께 화면에 보여줍니다.
        print(f"{number}. {value}")  # 사용자가 고를 수 있는 번호 메뉴를 출력합니다.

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
    selected[column_name] = chosen_value  # 선택한 값을 나중에 예측할 때 사용하도록 저장합니다.
    filtered = filtered[filtered[column_name] == chosen_value].copy()  # 앞서 선택한 조건과 일치하는 행만 남깁니다.
    return chosen_value  # 선택한 값을 함수 호출한 곳으로 돌려줍니다.


product_name = select_option("product_name", "음료")  # 음료명을 선택합니다.
size = select_option("size", "사이즈")  # 음료명에 맞는 사이즈를 선택합니다.
milk = select_option("milk", "우유")  # 앞선 조건에 맞는 우유 옵션을 선택합니다.
whip = select_option("whip", "휘핑 여부")  # 앞선 조건에 맞는 휘핑 여부를 선택합니다.

if all([product_name is not None, size is not None, milk is not None, whip is not None]):  # 모든 선택이 완료되었는지 확인합니다.
    input_row = pd.DataFrame(  # 모델에 넣을 선택 정보를 하나의 행으로 만듭니다.
        [{
            "product_name": product_name,
            "size": size,
            "milk": milk,
            "whip": whip,
        }]
    )  # 예측에 사용할 데이터프레임을 완성합니다.

    predicted_calories = model.predict(input_row)[0]  # 불러온 모델로 칼로리를 예측합니다.
    print("\n선택한 음료 정보")  # 예측 결과 전에 선택 내용을 표시합니다.
    print(f"음료: {product_name}")  # 선택한 음료명을 출력합니다.
    print(f"사이즈: {size}")  # 선택한 사이즈를 출력합니다.
    print(f"우유 코드: {milk}")  # 선택한 우유 값을 출력합니다.
    print(f"휘핑 코드: {whip}")  # 선택한 휘핑 값을 출력합니다.
    print(f"예상 칼로리: {predicted_calories:.1f} kcal")  # 예측된 칼로리를 소수점 한 자리와 kcal로 출력합니다.
