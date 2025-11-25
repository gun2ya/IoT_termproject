import RPi.GPIO as GPIO
import time

# ---------------------------------------------------------
# TTP223B 정전식 터치 센서 모듈 제어 예제
# ---------------------------------------------------------
# TTP223B는 손가락 터치를 감지하여 디지털 신호를 출력합니다.
#
# 연결 예시:
# VCC -> RPi 3.3V (또는 5V, 3.3V 권장)
# GND -> RPi GND
# SIG -> RPi GPIO 24
#
# 동작 모드 (일반적인 모듈 설정):
# - 터치 시: HIGH (1) 출력 (LED 켜짐)
# - 떼었을 때: LOW (0) 출력
# ---------------------------------------------------------

# 핀 설정 (BCM 모드 기준)
TOUCH_PIN = 24

# GPIO 설정
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# 터치 센서 핀을 입력으로 설정
# TTP223은 능동적으로 HIGH/LOW를 출력하므로 내부 풀업/풀다운이 필수는 아니지만,
# 플로팅 방지를 위해 PUD_DOWN을 설정하는 것이 안전할 수 있습니다.
# (모듈에 따라 다를 수 있으니 동작이 이상하면 PUD_OFF로 변경해보세요)
GPIO.setup(TOUCH_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

def touch_callback(channel):
    """
    터치 상태가 변할 때 호출되는 콜백 함수
    """
    if GPIO.input(TOUCH_PIN) == GPIO.HIGH:
        print("터치 감지됨! (Touched)")
    else:
        print("터치 해제됨! (Released)")

try:
    print("TTP223B 터치 센서 테스트 시작 (Ctrl+C로 종료)")
    print("센서를 터치해보세요...")

    # 이벤트 감지 설정 (Rising edge: LOW -> HIGH 로 변할 때, 즉 터치했을 때)
    # BOTH를 사용하여 터치와 해제 모두 감지
    GPIO.add_event_detect(TOUCH_PIN, GPIO.BOTH, callback=touch_callback, bouncetime=100)

    while True:
        # 메인 루프
        time.sleep(1)

except KeyboardInterrupt:
    print("\n테스트 종료")

finally:
    GPIO.cleanup()
