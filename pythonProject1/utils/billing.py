import os
import datetime

def save_receipt(count, product_prices):
    now_time = datetime.datetime.now()
    formatted_time = now_time.strftime("%Y-%m-%d %H.%M.%S")
    total = 0
    os.makedirs("receipts", exist_ok=True)
    transaction_file_path = os.path.join("receipts", f"Transaction - {formatted_time}.txt")

    with open(transaction_file_path, "w", encoding="utf-8") as file:
        file.write("=================================================================\n")
        file.write("                       🧾 BILL OF PURCHASE                        \n")
        file.write("=================================================================\n")
        file.write(f"🕒 Date/Time: {now_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        file.write("-----------------------------------------------------------------\n")
        file.write(f"{'Product Name':<30}{'Qty':<8}{'Price (VND)':<15}{'Subtotal (VND)':<15}\n")
        file.write("-----------------------------------------------------------------\n")

        for product_name, quantity in count.items():
            if product_name != "Unknown" and quantity > 0:
                price = round(product_prices.get(product_name, 0))
                subtotal = quantity * price
                total += subtotal
                file.write(f"{product_name:<30}{quantity:<8}{price:<15,}{subtotal:<15,}\n")

        file.write("-----------------------------------------------------------------\n")
        file.write(f"{'TOTAL':<53}{total:<15,}\n")
        file.write("=================================================================\n")
        file.write(f"📝 Bill saved to: {transaction_file_path}\n")

    print(f"\n✅ Tổng tiền: {total:,} VND")

    return total, transaction_file_path










# import os
# import datetime
#
# def save_receipt(count, product_prices):
#     now_time = datetime.datetime.now()
#     formatted_time = now_time.strftime("%Y-%m-%d %H.%M.%S")
#     total = 0
#     os.makedirs("receipts", exist_ok=True)
#     transaction_file_path = os.path.join("receipts", f"Transaction - {formatted_time}.txt")
#
#     with open(transaction_file_path, "w", encoding="utf-8") as file:
#         file.write("=================================================================\n")
#         file.write("                       🧾 BILL OF PURCHASE                        \n")
#         file.write("=================================================================\n")
#         file.write(f"🕒 Date/Time: {now_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
#         file.write("-----------------------------------------------------------------\n")
#         file.write(f"{'Product Name':<30}{'Qty':<8}{'Price (VND)':<15}{'Subtotal (VND)':<15}\n")
#         file.write("-----------------------------------------------------------------\n")
#
#         for product_name, quantity in count.items():
#             if product_name != "Unknown" and quantity > 0:
#                 price = round(product_prices.get(product_name, 0))
#                 subtotal = quantity * price
#                 total += subtotal
#                 file.write(f"{product_name:<30}{quantity:<8}{price:<15,}{subtotal:<15,}\n")
#
#         file.write("-----------------------------------------------------------------\n")
#         file.write(f"{'TOTAL':<53}{total:<15,}\n")
#         file.write("=================================================================\n")
#         file.write(f"📝 Bill saved to: {transaction_file_path}\n")
#
#     print(f"\n✅ Total: {total:,} VND")
#     print(f"🧾 Bill saved to: {transaction_file_path}\n")
#
#     return total, transaction_file_path

