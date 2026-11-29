
"""
Simulasi perangkat IoT untuk tugas individu.
Fungsi:
1. Mengirim suhu setiap 3 detik.
2. Menerima perintah relay ON/OFF.
3. Menerima nilai PWM 0-255 untuk simulasi kecerahan LED.
"""

import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "PythonDevice-2410010597"

# Topik MQTT sesuai NIM
TOPIC_SUHU = "iot/2410010597/sensor/suhu"
TOPIC_RELAY = "iot/2410010597/aktuator/relay"
TOPIC_PWM = "iot/2410010597/aktuator/pwm"

INTERVAL_PUBLISH = 3

# ================= STATE GLOBAL =================
relay_state = "OFF"
pwm_value = 0

# ================= CALLBACK MQTT =================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Terhubung ke broker")

        client.subscribe(TOPIC_RELAY)
        client.subscribe(TOPIC_PWM)

        print(f"[MQTT] Subscribe: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe: {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {rc}")


def on_message(client, userdata, msg):
    global relay_state, pwm_value

    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    # Kontrol relay GPIO 26
    if msg.topic == TOPIC_RELAY:
        if payload == "ON":
            relay_state = "ON"
            print("[RELAY GPIO 26] MENYALA")

        elif payload == "OFF":
            relay_state = "OFF"
            print("[RELAY GPIO 26] MATI")

        else:
            print(f"[RELAY] Perintah tidak dikenal: {payload}")

    # Kontrol PWM LED GPIO 2
    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(payload)

            if 0 <= nilai <= 255:
                pwm_value = nilai
                print(f"[PWM GPIO 2] Nilai: {pwm_value}")
                print(f"[LED] Kecerahan: {pwm_value}/255")
            else:
                print("[PWM] Nilai harus antara 0 sampai 255")

        except ValueError:
            print("[PWM] Perintah harus berupa angka")


# ================= PEMBACAAN SENSOR =================
def baca_suhu():
    # Simulasi pembacaan suhu DHT22
    base = 27.0
    noise = random.uniform(-1.5, 1.5)
    return round(base + noise, 2)


# ================= PUBLISH SENSOR =================
def publish_loop(client):
    while True:
        suhu = baca_suhu()

        client.publish(TOPIC_SUHU, str(suhu), qos=0)
        print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")

        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311
    )

    client.on_connect = on_connect
    client.on_message = on_message

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

    client.loop_start()
    time.sleep(1)

    publisher = threading.Thread(
        target=publish_loop,
        args=(client,),
        daemon=True
    )
    publisher.start()

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()