// Alarma del Sistema de Seguridad
// 'A' = activar alarma (suena hasta recibir 'N' o hasta 15 segundos)
// 'N' = silenciar
#define PIN_BUZZER 8

const unsigned long DURACION_MAX = 15000;   // ms
bool alarmaActiva = false;
bool tonoEncendido = false;
unsigned long inicioAlarma = 0;

void detener() {
  alarmaActiva = false;
  tonoEncendido = false;
  noTone(PIN_BUZZER);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_BUZZER, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'A') {
      alarmaActiva = true;
      inicioAlarma = millis();
    } else if (c == 'N') {
      detener();
    }
  }

  if (alarmaActiva) {
    unsigned long t = millis() - inicioAlarma;
    if (t > DURACION_MAX) {
      detener();
      return;
    }
    // Ciclo de 800 ms: 500 ms suena, 300 ms silencio
    bool debeSonar = (t % 800) < 500;
    if (debeSonar && !tonoEncendido) {
      tone(PIN_BUZZER, 2000);
      tonoEncendido = true;
    } else if (!debeSonar && tonoEncendido) {
      noTone(PIN_BUZZER);
      tonoEncendido = false;
    }
  }
}
