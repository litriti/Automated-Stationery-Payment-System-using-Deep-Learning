
import time
import cv2


def calculate_and_display_fps(frame, start_time=None, font_scale=0.7, font_thickness=2, color=(0, 255, 0), custom_position=None):
    if start_time is None:
        start_time = getattr(calculate_and_display_fps, "_last_time", time.time())
    end_time = time.time()
    time_diff = end_time - start_time
    if time_diff <= 0:
        time_diff = 1e-6
    fps = 1.0 / time_diff
    fps_text = f"FPS: {fps:.0f}"
    (text_width, text_height), _ = cv2.getTextSize(fps_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness)
    if custom_position:
        position = custom_position
    else:
        position = (frame.shape[1] - text_width - 10, text_height + 10)

    cv2.rectangle(frame, (position[0] - 5, position[1] - text_height - 5),
                  (position[0] + text_width + 5, position[1] + 5), (0, 0, 0), -1)
    cv2.putText(frame, fps_text, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, font_thickness, cv2.LINE_AA)
    calculate_and_display_fps._last_time = end_time
    return frame, fps
