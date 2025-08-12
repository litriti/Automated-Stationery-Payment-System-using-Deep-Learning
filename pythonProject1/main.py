import cv2
import numpy as np
from collections import defaultdict
import database, time, config
from detector import YOLOModel
from utils.fps import calculate_and_display_fps
from track2 import BYTETrackerArgs, BYTETracker
from utils.billing import save_receipt


def process_single_frame(frame, yolo_detector, tracker, product_prices,
                         confirmed_products, tracked_ids, current_frame_ids,
                         start_time, is_image=False):
    frame_h, frame_w = frame.shape[:2]
    frame_size = np.array([frame_h, frame_w])

    boxes, scores, class_ids = yolo_detector.detect_objects(frame)
    detections = np.array([[*b.tolist(), s, l] for b, s, l in zip(boxes, scores, class_ids)])

    detected_products = []

    if len(detections) > 0:
        online_targets = tracker.update(detections, frame_size, frame_size)

        for track in online_targets:
            x1, y1, x2, y2 = track.tlbr
            class_id = int(track.class_id)
            track_id = int(track.track_id)
            class_name = config.class_names[class_id] if 0 <= class_id < len(config.class_names) else "Unknown"

            # Draw bounding box and label
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            label = f"Id: {track_id} {class_name} Score: {round(track.score, 2)}"
            cv2.putText(frame, label, (int(x1), int(y1) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            detected_products.append((class_name, float(track.score)))

    # Show invoice details
    y_offset = 30
    total = 0
    for pname, quantity in confirmed_products.items():
        if pname != "Unknown" and quantity > 0:
            price = round(product_prices[pname])
            subtotal = price * quantity
            total += subtotal
            line = f"{pname}: {quantity} x {price:,} = {subtotal:,} VND"
            cv2.putText(frame, line, (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            y_offset += 25

    # Total line
    total_text = f"Total: {total:,} VND"
    cv2.putText(frame, total_text, (10, y_offset + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # Display FPS below the total line (only once)
    fps_y = y_offset + 40
    frame, fps = calculate_and_display_fps(
        frame,
        custom_position=(10, fps_y),
        font_scale=0.6,
        font_thickness=1,
        color=(0, 255, 0)
    )

    # Image input mode: wait for key
    if is_image:
        key = cv2.waitKey(0) & 0xFF
        if key == ord('s'):
            if confirmed_products:
                total, path = save_receipt(confirmed_products, product_prices)
            else:
                print("⚠️ Chưa có sản phẩm nào để lưu.")
        elif key == ord('q'):
            print("🔒 Thoát.")
        cv2.destroyAllWindows()

    return frame, detected_products, fps



def main():
    input_source = "webcam"  # "image", "video", "webcam"
    image_path = r"D:\DoAnSIC\videos\test.jpg"
    video_path = r"D:\DoAnSIC\videos\b.mp4"

    model_path = r"D:\DoAnSIC\CV\pythonProject1\best_yolov8s.onnx"
    yolo_detector = YOLOModel(model_path, conf_thres=0.5, iou_thres=0.6)

    args = BYTETrackerArgs(track_thresh=0.35, track_buffer=30, mot20=True,
                           match_thresh=0.4, aspect_ratio_thresh=0.3, min_box_area=30)
    online_tracker = BYTETracker(args)

    product_prices = database.get_product_prices()

    tracked_ids = defaultdict(set)
    current_frame_ids = defaultdict(set)
    last_detected_products = []
    confirmed_products = defaultdict(int)
    low_conf_products = []
    popup_active = False
    current_popup_index = 0


    cap = None
    if input_source == "image":
        frame = cv2.imread(image_path)
        if frame is None:
            print("❌ Không thể đọc ảnh.")
            return
        frame, last_detected_products, fps = process_single_frame(
            frame, yolo_detector, online_tracker,
            product_prices, confirmed_products,
            tracked_ids, current_frame_ids,
            time.time(), is_image=True
        )
        cv2.imshow("detect", frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    else:
        cap = cv2.VideoCapture(0 if input_source == "webcam" else video_path)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 640)

        if not cap.isOpened():
            print("❌ Không thể mở nguồn video/webcam.")
            return
        rotate_count = 0
        while True:
            start_time = time.time()
            ret, frame = cap.read()
            if not ret or frame is None:
                break

            # Xoay thủ công theo số lần bấm 'r'
            if rotate_count % 4 == 1:
                frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
            elif rotate_count % 4 == 2:
                frame = cv2.rotate(frame, cv2.ROTATE_180)
            elif rotate_count % 4 == 3:
                frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)


            frame, last_detected_products, fps = process_single_frame(
                frame, yolo_detector, online_tracker,
                product_prices, confirmed_products,
                tracked_ids, current_frame_ids,
                start_time, is_image=False
            )


            if popup_active and current_popup_index < len(low_conf_products):
                pname, pscore = low_conf_products[current_popup_index]
                text = f"Add {pname} Score: {pscore:.2f} (y/n)"
                font = cv2.FONT_HERSHEY_SIMPLEX
                scale = 0.8
                thickness = 2
                text_x = 50
                text_y = frame.shape[0] - 50
                cv2.putText(frame, text, (text_x, text_y), font, scale, (0, 0, 255), thickness)

            # display_frame = cv2.resize(frame, (920, 640))

            cv2.imshow("detect", cv2.resize(frame, (1280, 720)))

            key = cv2.waitKey(1) & 0xFF

            if key == ord('s'):
                if confirmed_products:
                    total, path = save_receipt(confirmed_products, product_prices)
                    print(f"💾 Đã lưu hóa đơn tại: {path}")
                    confirmed_products.clear()
                else:
                    print("⚠️ Chưa có sản phẩm nào để lưu.")

            elif key == ord('q'):
                print("🔒 Thoát chương trình.")
                break

            elif key == 13:  # ENTER
                if last_detected_products:
                    low_conf_products.clear()
                    for name, score in last_detected_products:
                        if name == "Unknown":
                            continue
                        if score >= 0.75:
                            confirmed_products[name] += 1
                            print(f"✅ Đã thêm: {name} (score: {score:.2f})")
                        else:
                            low_conf_products.append((name, score))
                    if low_conf_products:
                        popup_active = True
                        current_popup_index = 0
                        print(f"⚠️ Có {len(low_conf_products)} sản phẩm cần xác nhận.")
                else:
                    print("⚠️ Không phát hiện sản phẩm.")

            if popup_active and low_conf_products:
                if key == ord('y'):
                    name, _ = low_conf_products[current_popup_index]
                    confirmed_products[name] += 1
                    print(f"✅ Đã thêm thủ công: {name}")
                    current_popup_index += 1
                elif key == ord('n'):
                    name, _ = low_conf_products[current_popup_index]
                    print(f"⏭️ Đã bỏ qua: {name}")
                    current_popup_index += 1


                if current_popup_index >= len(low_conf_products):
                    popup_active = False
                    low_conf_products.clear()
                    print("✅ Đã xử lý xong các sản phẩm cần xác nhận.")
            elif key == ord('r'):
                rotate_count += 1
                print("🔄 Đã xoay khung hình 90 độ.")

        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
