import RPi.GPIO as GPIO
import time

# ---------------------------------------------------------
# N20 DC 기어드 모터 제어 예제 (Raspberry Pi + 모터 드라이버)
# ---------------------------------------------------------
# 주의: 라즈베리파이 GPIO 핀은 모터를 직접 구동할 전력이 부족합니다.
# 반드시 모터 드라이버(예: L298N, L9110S, TB6612FNG 등)를 사용해야 합니다.
#
# 연결 예시 (L298N 또는 L9110S 기준):
# Motor Driver IN1  -> RPi GPIO 17
# Motor Driver IN2  -> RPi GPIO 27
# Motor Driver ENA  -> RPi GPIO 22 (속도 제어용 PWM, 드라이버에 따라 없을 수 있음)
# Motor Driver VCC  -> 외부 전원 (+) (모터 전압에 맞게, 보통 5V~12V)
# Motor Driver GND  -> 외부 전원 (-) 및 라즈베리파이 GND (공통 접지 필수!)
# Motor Output A/B  -> N20 모터 연결
# ---------------------------------------------------------

# 핀 설정 (BCM 모드 기준)
IN1_PIN = 17
IN2_PIN = 27
PWM_PIN = 22  # 속도 제어 핀 (L9110S의 경우 IN1/IN2 중 하나에 PWM을 걸기도 함)

# GPIO 설정
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

GPIO.setup(IN1_PIN, GPIO.OUT)
GPIO.setup(IN2_PIN, GPIO.OUT)
GPIO.setup(PWM_PIN, GPIO.OUT)

# PWM 인스턴스 생성 (주파수 100Hz)
pwm = GPIO.PWM(PWM_PIN, 100)
pwm.start(0)  # 초기 듀티 사이클 0 (정지)

def motor_forward(speed):
    """
    모터를 정방향으로 회전합니다.
    speed: 0 ~ 100 (속도 %)
    """
    GPIO.output(IN1_PIN, GPIO.HIGH)
    GPIO.output(IN2_PIN, GPIO.LOW)
    pwm.ChangeDutyCycle(speed)
    print(f"전진: 속도 {speed}%")

def motor_backward(speed):
    """
    모터를 역방향으로 회전합니다.
    speed: 0 ~ 100 (속도 %)
    """
    GPIO.output(IN1_PIN, GPIO.LOW)
    GPIO.output(IN2_PIN, GPIO.HIGH)
    pwm.ChangeDutyCycle(speed)
    print(f"후진: 속도 {speed}%")

def motor_stop():
    """
    모터를 정지합니다.
    """
    GPIO.output(IN1_PIN, GPIO.LOW)
    GPIO.output(IN2_PIN, GPIO.LOW)
    pwm.ChangeDutyCycle(0)
    print("정지")

try:
    print("모터 테스트 시작 (Ctrl+C로 종료)")
    
    while True:
        # 1. 전진 (50% 속도)
        motor_forward(50)
        time.sleep(2)
        
        # 2. 정지
        motor_stop()
        time.sleep(1)
        
        # 3. 후진 (80% 속도)
        motor_backward(80)
        time.sleep(2)
        
        # 4. 정지
        motor_stop()
        time.sleep(1)
        
        # 5. 가속 테스트
        print("가속 테스트...")
        GPIO.output(IN1_PIN, GPIO.HIGH)
        GPIO.output(IN2_PIN, GPIO.LOW)
        for s in range(0, 101, 10):
            pwm.ChangeDutyCycle(s)
            time.sleep(0.2)
        
        motor_stop()
        time.sleep(1)

except KeyboardInterrupt:
    print("\n테스트 종료")

finally:
    # 종료 시 GPIO 정리
    pwm.stop()
    GPIO.cleanup()
