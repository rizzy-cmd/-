import os
import datetime
import numpy as np
import cv2
from PIL import Image


def robust_correction(image):
    # находим 2-й и 98-й перцентили (отсекаем шум)
    p2, p98 = np.percentile(image, (2, 98))
    # обрезаем значения за этими пределами
    img_rescaled = np.clip(image, p2, p98)
    # растягиваем оставшийся диапазон
    img_rescaled = (img_rescaled - p2) / (p98 - p2 + 1e-5) * 255.0
    return img_rescaled.astype(np.uint8)


def main():
    while True:
        print("-" * 50)
        filename = input("Введите имя файла (image1.png или image2.png).\nДля выхода введите 0: ")

        if filename == "0":
            print("Завершение работы...")
            break

        base_dir = "Lab2_Media"
        input_path = os.path.join(base_dir, "data", "input", filename)

        timestamp = datetime.datetime.now().strftime("%H-%M-%S")
        output_filename = f"result_{filename.split('.')[0]}_{timestamp}.jpg"
        output_path = os.path.join(base_dir, "data", "output", output_filename)
        log_path = os.path.join(base_dir, "logs", "history.txt")

        os.makedirs(os.path.join(base_dir, "data", "output"), exist_ok=True)

        filter_name = "Детектор Кэнни + Робастная коррекция"
        status = ""

        try:
            # 1. Сначала проверяем, существует ли файл вообще
            if not os.path.exists(input_path):
                raise FileNotFoundError

            # 2. РЕАЛЬНАЯ ПРОВЕРКА ПРАВ НА РЕДАКТИРОВАНИЕ
            try:
                with open(input_path, 'a') as test_write:
                    pass
            except PermissionError:
                raise PermissionError

                # 3. Если проверка прошла, значит файл доступен для записи
            pil_img = Image.open(input_path)
            img_cv = cv2.cvtColor(np.array(pil_img.convert('RGB')), cv2.COLOR_RGB2BGR)

            # Обработка
            robust_img = robust_correction(img_cv)
            gray_img = cv2.cvtColor(robust_img, cv2.COLOR_BGR2GRAY)
            canny_edges = cv2.Canny(gray_img, threshold1=100, threshold2=200)

            final_result = robust_img.copy()
            final_result[canny_edges != 0] = [0, 0, 255]

            # Сохраняем результат в папку output
            cv2.imwrite(output_path, final_result)

            status = "Успешно"
            print(f"\nУспех! Обработка завершена. Файл сохранен: {output_path}")

        except PermissionError:
            status = "Ошибка доступа"
            print(f"\nОшибка: Нет прав на чтение файла {filename}. Обратитесь к администратору")
        except FileNotFoundError:
            status = "Файл не найден"
            print("\nОшибка: Файл не найден")
        except Exception as e:
            status = f"Ошибка: {e}"
            print(f"\nПроизошла ошибка: {e}")

        finally:
            try:
                with open(log_path, "a", encoding="UTF-8") as log_file:
                    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    log_entry = f"[{now}] Файл: {filename} | Фильтр: {filter_name} | Статус: {status}\n"
                    log_file.write(log_entry)
                    print("Информация добавлена в журнал history.txt")
            except Exception as log_err:
                print(f"Не удалось записать лог: {log_err}")


if __name__ == "__main__":
    main()