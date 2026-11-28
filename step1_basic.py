from hub import port
import color_sensor
import motor_pair
import runloop

LEFT_MOTOR = port.A
RIGHT_MOTOR = port.B
COLOR_SENSOR = port.C

# Підберіть поріг за замірами на вашій карті (між чорним і білим)
THRESHOLD = 45
BASE_SPEED = 250
TURN_STEERING = 35


async def main():
    motor_pair.pair(motor_pair.PAIR_1, LEFT_MOTOR, RIGHT_MOTOR)

    # Рухаємось по краю чорної лінії протягом 6000 мс (6 секунд)
    elapsed = 0
    step_ms = 20

    while elapsed < 6000:
        reflection = color_sensor.reflection(COLOR_SENSOR)

        if reflection < THRESHOLD:
            # Датчик на чорній смузі — коригуємо курс в один бік
            motor_pair.move(motor_pair.PAIR_1, TURN_STEERING, velocity=BASE_SPEED)
        else:
            # Датчик на білому фоні — коригуємо курс в інший бік
            motor_pair.move(motor_pair.PAIR_1, -TURN_STEERING, velocity=BASE_SPEED)

        await runloop.sleep_ms(step_ms)
        elapsed += step_ms

    motor_pair.stop(motor_pair.PAIR_1)


runloop.run(main())
