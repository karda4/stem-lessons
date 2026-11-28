from hub import port
import color_sensor
import runloop

COLOR_SENSOR = port.C


async def main():
    while True:
        reflection = color_sensor.reflection(COLOR_SENSOR)
        print(reflection)


runloop.run(main())
