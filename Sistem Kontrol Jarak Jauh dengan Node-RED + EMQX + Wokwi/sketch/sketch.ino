
#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

// WiFi Wokwi
const char* ssid = "Wokwi-GUEST";
const char* password = "";

// Broker EMQX
const char* mqtt_server = "broker.emqx.io";
const int mqtt_port = 1883;

// NIM
const char* topic_suhu = "iot/2410010597/sensor/suhu";
const char* topic_led = "iot/2410010597/aktuator/led";
const char* topic_status = "iot/2410010597/status/led";

// Pin
#define DHTPIN 15
#define DHTTYPE DHT22
#define LED_PIN 2

WiFiClient espClient;
PubSubClient client(espClient);
DHT dht(DHTPIN, DHTTYPE);

unsigned long lastPublish = 0;

void callback(char* topic, byte* payload, unsigned int length) {
  String pesan = "";

  for (int i = 0; i < length; i++) {
    pesan += (char)payload[i];
  }

  if (String(topic) == topic_led) {
    if (pesan == "ON") {
      digitalWrite(LED_PIN, HIGH);
      client.publish(topic_status, "ON");
      Serial.println("LED MENYALA");
    } 
    else if (pesan == "OFF") {
      digitalWrite(LED_PIN, LOW);
      client.publish(topic_status, "OFF");
      Serial.println("LED MATI");
    }
  }
}

void connectWiFi() {
  WiFi.begin(ssid, password);

  Serial.print("Menghubungkan WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi terhubung!");
}

void reconnectMQTT() {
  while (!client.connected()) {
    Serial.print("Menghubungkan EMQX...");

    if (client.connect("ESP32-2410010597")) {
      Serial.println("Terhubung!");

      client.subscribe(topic_led);
      client.publish(topic_status, "OFF");
    } 
    else {
      Serial.print("Gagal, kode: ");
      Serial.println(client.state());
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  dht.begin();

  connectWiFi();

  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);
}

void loop() {
  if (!client.connected()) {
    reconnectMQTT();
  }

  client.loop();

  if (millis() - lastPublish >= 5000) {
    lastPublish = millis();

    float suhu = dht.readTemperature();

    if (!isnan(suhu)) {
      char data[10];
      dtostrf(suhu, 4, 2, data);

      client.publish(topic_suhu, data);

      Serial.print("Suhu: ");
      Serial.print(data);
      Serial.println(" °C");
    } else {
      Serial.println("Gagal membaca DHT22");
    }
  }
}