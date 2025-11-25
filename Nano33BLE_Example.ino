/*
  Arduino Nano 33 BLE Rev2 - BLE LED Control Example

  이 코드는 Arduino Nano 33 BLE (Rev2 포함)에서 Bluetooth Low Energy(BLE)를
  사용하여 내장 LED를 제어하는 예제입니다.

  [사용 방법]
  1. Arduino IDE에서 'ArduinoBLE' 라이브러리를 설치해야 합니다.
     (스케치 -> 라이브러리 포함하기 -> 라이브러리 관리 -> "ArduinoBLE" 검색 및
  설치)
  2. 이 코드를 아두이노 보드에 업로드합니다.
  3. 스마트폰에서 'nRF Connect' 또는 'LightBlue' 같은 BLE 앱을 실행합니다.
  4. "Nano33BLE_LED" 라는 이름의 장치를 찾아 연결합니다.
  5. 서비스 UUID: 19B10000-E8F2-537E-4F6C-D104768A1214
  6. 특성(Characteristic) UUID: 19B10001-E8F2-537E-4F6C-D104768A1214
  7. 해당 특성에 값 '01' (Hex)을 쓰면 LED가 켜지고, '00'을 쓰면 꺼집니다.
*/

#include <ArduinoBLE.h>

// BLE 서비스 및 특성 정의 (UUID는 임의로 생성된 값입니다)
BLEService ledService("19B10000-E8F2-537E-4F6C-D104768A1214");

// LED 제어를 위한 특성 (Read, Write 가능)
BLEByteCharacteristic
    switchCharacteristic("19B10001-E8F2-537E-4F6C-D104768A1214",
                         BLERead | BLEWrite);

const int ledPin = LED_BUILTIN; // 내장 LED 핀

void setup() {
  Serial.begin(9600);
  // 시리얼 모니터가 열릴 때까지 기다림 (필요 없으면 주석 처리)
  // while (!Serial);

  pinMode(ledPin, OUTPUT);

  // BLE 모듈 초기화
  if (!BLE.begin()) {
    Serial.println("BLE 시작 실패!");
    while (1)
      ;
  }

  // BLE 장치 이름 및 서비스 설정
  BLE.setLocalName("Nano33BLE_LED");
  BLE.setAdvertisedService(ledService);

  // 서비스에 특성 추가
  ledService.addCharacteristic(switchCharacteristic);

  // BLE에 서비스 추가
  BLE.addService(ledService);

  // 특성 초기값 설정 (0 = 꺼짐)
  switchCharacteristic.writeValue(0);

  // BLE 광고 시작 (다른 장치가 찾을 수 있게 함)
  BLE.advertise();

  Serial.println("BLE LED 제어 장치가 준비되었습니다.");
}

void loop() {
  // 중앙 장치(Central Device, 예: 스마트폰)의 연결을 기다림
  BLEDevice central = BLE.central();

  // 중앙 장치가 연결되었을 때
  if (central) {
    Serial.print("연결됨: ");
    Serial.println(central.address());

    // 연결되어 있는 동안 반복
    while (central.connected()) {
      // 특성 값이 변경되었는지 확인 (스마트폰에서 값을 썼을 때)
      if (switchCharacteristic.written()) {
        if (switchCharacteristic.value()) {
          Serial.println("LED ON");
          digitalWrite(ledPin, HIGH); // LED 켜기
        } else {
          Serial.println("LED OFF");
          digitalWrite(ledPin, LOW); // LED 끄기
        }
      }
    }

    // 연결이 끊어졌을 때
    Serial.print("연결 해제됨: ");
    Serial.println(central.address());
  }
}
