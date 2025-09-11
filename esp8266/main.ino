#include <Arduino.h>

const int PIN_L_IN1 = D1;   // GPIO5
const int PIN_L_IN2 = D2;   // GPIO4
const int PIN_L_PWM = D5;   // GPIO14 (PWM)

const int PIN_R_IN1 = D6;   // GPIO12
const int PIN_R_IN2 = D7;   // GPIO13
const int PIN_R_PWM = D8;   // GPIO15 (PWM)  <-- jeśli kłopot z boot, zamień rolami z którymś IN

const float BASE = 0.14f;   // rozstaw kół [m]
const float V_MAX = 0.40f;  // m/s (do mapowania na PWM)
const float W_MAX = 1.50f;  // rad/s (tylko pomocniczo po stronie RPi)

const unsigned long CMD_TIMEOUT_MS = 300;
unsigned long last_cmd_ms = 0;

HardwareSerial &uart = Serial; // UART0: RX0=GPIO3(D9), TX0=GPIO1(D10)

void setSide(bool left, float v_side) {
  bool dir_fwd = (v_side >= 0.0f);
  float mag = fabsf(v_side) / V_MAX;        // [0..1]
  mag = constrain(mag, 0.0f, 1.0f);
  int pwm = (int)(255.0f * mag);            // 8-bit PWM

  int IN1 = left ? PIN_L_IN1 : PIN_R_IN1;
  int IN2 = left ? PIN_L_IN2 : PIN_R_IN2;
  int PWM = left ? PIN_L_PWM : PIN_R_PWM;

  digitalWrite(IN1, dir_fwd ? HIGH : LOW);
  digitalWrite(IN2, dir_fwd ? LOW  : HIGH);

  analogWrite(PWM, pwm);
}

void applyCmd(float v, float w) {
  float vL = v - 0.5f * w * BASE;
  float vR = v + 0.5f * w * BASE;
  setSide(true,  vL);
  setSide(false, vR);
}

bool parseCmd(const String &line, float &v, float &w) {
  int star = line.lastIndexOf('*');
  if (star < 0) return false;

  String core = line.substring(0, star - 1);   // obetnij spację przed '*'
  String crcHex = line.substring(star + 1);    // po '*'
  crcHex.trim();
  if (crcHex.length() < 2) return false;

  uint8_t crc = 0;
  for (size_t i = 0; i < core.length(); ++i) crc += (uint8_t)core[i];
  uint8_t crc_rx = (uint8_t) strtol(crcHex.c_str(), nullptr, 16);
  if (crc != crc_rx) return false;

  int vpos = core.indexOf("V=");
  int wpos = core.indexOf("W=");
  if (vpos < 0 || wpos < 0) return false;

  int v_end = core.indexOf(' ', vpos);
  int w_end = core.indexOf(' ', wpos);
  if (v_end < 0) v_end = core.length();
  if (w_end < 0) w_end = core.length();

  v = core.substring(vpos + 2, v_end).toFloat();
  w = core.substring(wpos + 2, w_end).toFloat();
  return true;
}

void setup() {
  // Piny
  pinMode(PIN_L_IN1, OUTPUT); pinMode(PIN_L_IN2, OUTPUT); pinMode(PIN_L_PWM, OUTPUT);
  pinMode(PIN_R_IN1, OUTPUT); pinMode(PIN_R_IN2, OUTPUT); pinMode(PIN_R_PWM, OUTPUT);

  // Cicha praca: podnieś częstotliwość PWM (opcjonalnie 20 kHz)
  analogWriteFreq(20000);

  uart.begin(115200);

  last_cmd_ms = millis();
  applyCmd(0.0f, 0.0f);
}

void loop() {
  static String buf;

  while (uart.available()) {
    char c = uart.read();
    if (c == '\n') {
      float v = 0.0f, w = 0.0f;
      if (parseCmd(buf, v, w)) {
        last_cmd_ms = millis();
        if (v >  V_MAX) v = V_MAX; if (v < -V_MAX) v = -V_MAX;
        if (w >  W_MAX) w = W_MAX; if (w < -W_MAX) w = -W_MAX;
        applyCmd(v, w);
      }
      buf = "";
    } else {
      buf += c;
      if (buf.length() > 160) buf = ""; // zabezpieczenie przed przepełnieniem
    }
  }

  if (millis() - last_cmd_ms > CMD_TIMEOUT_MS) {
    applyCmd(0.0f, 0.0f);
  }
}
