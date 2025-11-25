import RPi.GPIO as GPIO
import time
import sys

# ---------------------------------------------------------
# 로드셀 (Load Cell) 5Kg + HX711 앰프 모듈 제어 예제
# ---------------------------------------------------------
# 로드셀은 미세한 전압 변화를 출력하므로 HX711과 같은 증폭기가 필수입니다.
#
# [연결 방법]
# 1. 로드셀 -> HX711
#    - Red (빨강)   -> E+
#    - Black (검정) -> E-
#    - White (흰색) -> A-
#    - Green (녹색) -> A+
#
# 2. HX711 -> Raspberry Pi
#    - VCC -> 3.3V (또는 5V)
#    - GND -> GND
#    - DT  (Data)  -> GPIO 5
#    - SCK (Clock) -> GPIO 6
# ---------------------------------------------------------

class SimpleHX711:
    def __init__(self, dout_pin, pd_sck_pin, gain=128):
        self.PD_SCK = pd_sck_pin
        self.DOUT = dout_pin
        
        GPIO.setup(self.PD_SCK, GPIO.OUT)
        GPIO.setup(self.DOUT, GPIO.IN)
        
        self.GAIN = 0
        self.OFFSET = 0
        self.SCALE = 1
        
        # 초기화
        GPIO.output(self.PD_SCK, False)
        self.set_gain(gain)

    def set_gain(self, gain):
        if gain == 128:
            self.GAIN = 1
        elif gain == 64:
            self.GAIN = 3
        elif gain == 32:
            self.GAIN = 2
        
        GPIO.output(self.PD_SCK, False)
        self.read()

    def is_ready(self):
        return GPIO.input(self.DOUT) == 0

    def read(self):
        # 데이터가 준비될 때까지 대기 (타임아웃 없음 주의)
        while not self.is_ready():
            pass

        count = 0
        # 24비트 데이터 읽기
        for i in range(24):
            GPIO.output(self.PD_SCK, True)
            count = count << 1
            GPIO.output(self.PD_SCK, False)
            if GPIO.input(self.DOUT):
                count += 1
        
        # Gain 설정에 따른 추가 클럭 펄스
        for i in range(self.GAIN):
            GPIO.output(self.PD_SCK, True)
            GPIO.output(self.PD_SCK, False)
            
        # 24비트 2의 보수 처리
        if count & 0x800000:
            count |= ~0xffffff
            
        return count

    def read_average(self, times=3):
        sum_val = 0
        for i in range(times):
            sum_val += self.read()
        return sum_val / times

    def get_value(self, times=3):
        return self.read_average(times) - self.OFFSET

    def get_units(self, times=3):
        return self.get_value(times) / self.SCALE

    def tare(self, times=15):
        sum_val = self.read_average(times)
        self.set_offset(sum_val)

    def set_scale(self, scale):
        self.SCALE = scale

    def set_offset(self, offset):
        self.OFFSET = offset

# ---------------------------------------------------------
# 메인 실행 코드
# ---------------------------------------------------------

# 핀 설정
DT_PIN = 5
SCK_PIN = 6

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

hx = SimpleHX711(DT_PIN, SCK_PIN)

# 기준값(Scale) 설정
# 이 값은 보정(Calibration) 과정을 통해 찾아야 합니다.
# 1. tare() 실행 후 무게가 0인지 확인
# 2. 알고 있는 무게(예: 100g)를 올리고 값을 읽음
# 3. 읽은 값 / 실제 무게 = reference_unit
# 예: 읽은 값이 20000이고 실제 무게가 100g이면, reference_unit = 200
reference_unit = 1  # 테스트를 위해 1로 설정, 실제 사용 시 보정 필요

try:
    print("로드셀 초기화 중... (아무것도 올리지 마세요)")
    hx.set_scale(reference_unit)
    hx.tare()  # 영점 조절
    print("영점 조절 완료! 물건을 올려보세요.")

    while True:
        # 무게 읽기 (5번 평균)
        val = hx.get_units(5)
        
        # 보기 좋게 출력 (소수점 1자리)
        # reference_unit이 정확하지 않으면 엉뚱한 숫자가 나옵니다.
        # 보정 전에는 raw 값을 확인해보는 것이 좋습니다.
        print(f"Weight: {val:.1f} (Raw: {hx.read_average(1):.0f})")
        
        hx.power_down()
        hx.power_up()
        time.sleep(0.5)

except KeyboardInterrupt:
    print("\n종료합니다.")

finally:
    GPIO.cleanup()
