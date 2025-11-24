import neopixel
import machine
from machine import Pin
import secrets
import time
import ubinascii
from umqtt.robust import MQTTClient 
import json

np = neopixel.NeoPixel(Pin(4),1)
np.fill((255,255,255))
np.write()

DELAY = 300

## MQTT
client_id = ubinascii.hexlify(machine.unique_id())
topic_hello = b'services/glowies/hello'
topic_last_will = b'services/glowies/bye'
my_topic = bytes('services/glowies/%s' % secrets.glowies.identifier, 'utf-8')
mqtt_server = secrets.mqtt.host
mqtt_port = secrets.mqtt.port
mqtt_user = secrets.mqtt.user
mqtt_password = secrets.mqtt.password
glowies_identifier = secrets.glowies.identifier
pixel_count = secrets.glowies.pixel_count

def mqtt_callback(topic, msg):
    print(f"Topic : {topic}")
    if topic == my_topic:
        data = json.loads(msg)
        print(f"my topic {data}")

def connect():
  # if you set keepalive value - you have to send something to mqtt server to inform that you are alive in less time than keepalive value of seconds.
  client = MQTTClient(client_id, mqtt_server, mqtt_port, mqtt_user, mqtt_password,keepalive=DELAY * 2)
  client.set_last_will(topic_last_will, '{ "status":"offline"} ', retain=False, qos=0)
  client.set_callback(mqtt_callback)
  client.connect()
  print(f"{stamp()} Connected to {mqtt_server} MQTT broker")
  print(f"{stamp()} Subscribing to {my_topic}")
  client.subscribe(my_topic)
  client.publish(topic_hello, bytes('{"identifier":"%s", "pixel_count":"%s"}' % (glowies_identifier, pixel_count), 'utf-8')) # FIXME this is static
  return client

def stamp():
    (year,month,mday,h,m,s,weekday,yearday) = utime.localtime()
    return f"{h}:{m:02d}:{s:02d}"
    
print(f"{stamp()} Starting up")
client = connect()

print(f"{stamp()} Connected to MQTT")
mqtt_keepalive = time.time()

while True:

    if time.time() - mqtt_keepalive > DELAY:
        mqtt_keepalive = time.time()
        print(f"{stamp()} Reconnecting MQTT...")
        client.reconnect()
    client.check_msg()
    time.sleep(0.1)
