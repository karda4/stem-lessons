from hub import port
import color_sensor
import motor_pair
import runloop

LEFT_MOTOR = port.A
RIGHT_MOTOR = port.B
COLOR_SENSOR = port.C

# Підберіть під ваше освітлення та карту (0..100)
BLACK_VAL = 18
WHITE_VAL = 85
THRESHOLD = (BLACK_VAL + WHITE_VAL) // 2

BASE_SPEED = 240
KP = 1.4
MAX_STEERING = 80

# Налаштування відновлення лінії при втраті (крок циклу = 20 мс)
STEP_MS = 20
LOST_LIMIT = 8          # 8 * 20 мс = 160 мс білого поля -> вважаємо, що лінію загублено
SEARCH_SPEED = 170
SEARCH_STEERING = 95
MAX_SEARCH_MS = 1800    # Максимум часу на пошук лінії за одну спробу


def clamp(value, min_val, max_val):
    if value < min_val:
        return min_val
    if value > max_val:
        return max_val
    return value


async def search_for_line(search_dir):
    """Повертає робота у бік останньої відомої лінії, поки не знайде її."""
    searched_ms = 0
    while searched_ms < MAX_SEARCH_MS:
        reflection = color_sensor.reflection(COLOR_SENSOR)
        # Якщо знову побачили темну ділянку — лінію знайдено
        if reflection < THRESHOLD:
            return True

        steering = int(clamp(search_dir * SEARCH_STEERING, -100, 100))
        motor_pair.move(motor_pair.PAIR_1, steering, velocity=SEARCH_SPEED)
        await runloop.sleep_ms(STEP_MS)
        searched_ms += STEP_MS

    return False


async def main():
    motor_pair.pair(motor_pair.PAIR_1, LEFT_MOTOR, RIGHT_MOTOR)

    # Початковий напрямок пошуку (+1 або -1); підлаштуйте під сторону краю лінії
    last_search_dir = 1
    lost_steps = 0
    total_ms = 0
    run_limit_ms = 12000

    while total_ms < run_limit_ms:
        reflection = color_sensor.reflection(COLOR_SENSOR)

        if reflection < THRESHOLD:
            # Датчик на чорній смузі: скидаємо лічильник втрати
            lost_steps = 0
            # Оновлюємо орієнтир напрямку повороту (якщо лінія піде різко вбік)
            last_search_dir = 1
        else:
            lost_steps += 1

        # Якщо занадто довго бачимо лише білий фон — запускаємо відновлення лінії
        if lost_steps >= LOST_LIMIT:
            motor_pair.stop(motor_pair.PAIR_1)
            found = await search_for_line(last_search_dir)
            lost_steps = 0
            if not found:
                # Спробуємо пошукати в протилежний бік як запасний варіант
                last_search_dir = -last_search_dir
                found = await search_for_line(last_search_dir)
                if not found:
                    break
            total_ms += MAX_SEARCH_MS
            continue

        # Пропорційна корекція руху біля порога
        error = THRESHOLD - reflection
        steering = int(clamp(error * KP, -MAX_STEERING, MAX_STEERING))
        motor_pair.move(motor_pair.PAIR_1, steering, velocity=BASE_SPEED)

        await runloop.sleep_ms(STEP_MS)
        total_ms += STEP_MS

    motor_pair.stop(motor_pair.PAIR_1)


runloop.run(main())
