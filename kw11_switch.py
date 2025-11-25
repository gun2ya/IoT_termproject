import RPi.GPIO as GPIO
import time

# ---------------------------------------------------------
# KW11-1 마이크로 스위치 (리미트 스위치) 제어 예제
# ---------------------------------------------------------
# KW11-1은 기계적인 충돌을 감지하거나 위치를 제한할 때 사용합니다.
# 핀 구성:
# 1. COM (Common) : 공통 단자 -> GND에 연결
# 2. NO (Normally Open) : 평소에 열려있음 (눌렀을 때 연결) -> GPIO 핀에 연결
# 3. NC (Normally Closed): 평소에 닫혀있음 (눌렀을 때 끊김) -> 사용 안 함 (필요 시 사용)
#
# 연결 예시:
# Switch COM -> RPi GND
# Switch NO  -> RPi GPIO 23
# ---------------------------------------------------------

# 핀 설정 (BCM 모드 기준)
SWITCH_PIN = 23

# GPIO 설정
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# 스위치 핀을 입력으로 설정하고, 내부 풀업 저항을 활성화합니다.
# 풀업(PULL_UP): 스위치가 열려있을 때(NO) HIGH(1) 상태 유지
# 스위치를 누르면(COM-NO 연결) GND와 연결되어 LOW(0) 상태가 됨
GPIO.setup(SWITCH_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

def switch_callback(channel):
    """
    스위치 상태가 변할 때 호출되는 콜백 함수
    """
    if GPIO.input(SWITCH_PIN) == GPIO.LOW:
        print("스위치 눌림! (Pressed)")
    else:
        print("스위치 떼짐! (Released)")

try:
    print("KW11-1 스위치 테스트 시작 (Ctrl+C로 종료)")
    print("스위치를 눌러보세요...")

    # 이벤트 감지 설정 (Falling edge: HIGH -> LOW 로 변할 때, 즉 눌렀을 때)
    # bouncetime=200 : 200ms 동안의 바운싱(접점 떨림) 현상 무시
    # BOTH를 사용하여 눌렀을 때와 뗐을 때 모두 감지하도록 설정
    GPIO.add_event_detect(SWITCH_PIN, GPIO.BOTH, callback=switch_callback, bouncetime=200)

    while True:
        # 메인 루프는 다른 작업을 수행할 수 있습니다.
        time.sleep(1)

except KeyboardInterrupt:
    print("\n테스트 종료")

finally:
    GPIO.cleanup()
