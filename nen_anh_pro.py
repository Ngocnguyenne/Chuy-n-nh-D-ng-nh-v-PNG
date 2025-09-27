import os
import tkinter as tk
from tkinter import filedialog, scrolledtext
from PIL import Image, ImageTk
import threading

# --- CÁC HÀM XỬ LÝ LÕI ---
def get_desktop_path():
    desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
    output_dir = os.path.join(desktop, "AnhDaNen_PNG")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir

def compress_image(input_path, output_dir, log_widget):
    base_name, _ = os.path.splitext(os.path.basename(input_path))
    output_path = os.path.join(output_dir, f"{base_name}.png")
    try:
        with Image.open(input_path) as img:
            img.save(output_path, 'PNG', compress_level=9)
        log_widget.insert(tk.END, f"[THÀNH CÔNG] Đã nén: {os.path.basename(input_path)}\n")
        return True
    except Exception as e:
        log_widget.insert(tk.END, f"[LỖI] Khi nén {os.path.basename(input_path)}: {e}\n")
        return False 

# CÁC HÀM ĐIỀU KHIỂN GIAO DIỆN 
def select_single_image(log_widget, buttons):
    for btn in buttons: btn.config(state=tk.DISABLED)
    filepath = filedialog.askopenfilename(
        title="Chọn một ảnh để nén",
        filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif"), ("All files", "*.*")]
    )
    if not filepath:
        log_widget.insert(tk.END, "[THÔNG BÁO] Đã hủy thao tác chọn một ảnh.\n")
        for btn in buttons: btn.config(state=tk.NORMAL) # Kích hoạt lại nút
        return
    log_widget.insert(tk.END, "tèn tén tèn ten\n")
    log_widget.insert(tk.END, f"Bắt đầu nén 1 ảnh...\n")
    output_dir = get_desktop_path()
    thread = threading.Thread(target=run_single_compression, args=(filepath, output_dir, log_widget, buttons))
    thread.start()

def run_single_compression(filepath, output_dir, log_widget, buttons):
    compress_image(filepath, output_dir, log_widget)
    log_widget.insert(tk.END, f"Hoàn thành! Kết quả được lưu tại: {output_dir}\n")
    log_widget.see(tk.END)
    for btn in buttons: btn.config(state=tk.NORMAL) # Kích hoạt lại nút khi xong

def select_multiple_images(log_widget, buttons):
    for btn in buttons: btn.config(state=tk.DISABLED)
    dirpath = filedialog.askdirectory(title="Chọn thư mục chứa nhiều ảnh")
    if not dirpath:
        log_widget.insert(tk.END, "[THÔNG BÁO] Đã hủy thao tác chọn thư mục.\n")
        for btn in buttons: btn.config(state=tk.NORMAL)
        return
    log_widget.insert(tk.END, "tèn tén tèn ten\n")
    log_widget.insert(tk.END, f"Bắt đầu nén hàng loạt trong thư mục: {dirpath}\n")
    thread = threading.Thread(target=run_batch_compression, args=(dirpath, log_widget, buttons))
    thread.start()

def run_batch_compression(dirpath, log_widget, buttons):
    output_dir = get_desktop_path()
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff')
    files_to_compress = [f for f in os.listdir(dirpath) if f.lower().endswith(supported_formats)]
    if not files_to_compress:
        log_widget.insert(tk.END, "[THÔNG BÁO] Không tìm thấy tệp ảnh nào trong thư mục đã chọn.\n")
        for btn in buttons: btn.config(state=tk.NORMAL)
        return
    success_count = 0
    for filename in files_to_compress:
        input_path = os.path.join(dirpath, filename)
        if compress_image(input_path, output_dir, log_widget):
            success_count += 1
        log_widget.see(tk.END)
    log_widget.insert(tk.END, f"Hoàn thành! Đã nén {success_count}/{len(files_to_compress)} ảnh. Kết quả được lưu tại: {output_dir}\n")
    log_widget.see(tk.END)
    for btn in buttons: btn.config(state=tk.NORMAL)
    
#  CÁC HÀM HIỆU ỨNG CHO NÚT 
def on_enter(e):
    e.widget['background'] = '#a2d2ff' # Màu xanh nhạt hơn

def on_leave(e):
    e.widget['background'] = '#bde0fe' # Màu gốc

#  THIẾT KẾ GIAO DIỆN CHÍNH 
def on_enter(e):
    # e.widget is the button itself
    e.widget.config(image=e.widget.hover_image) # Đổi sang ảnh hover

def on_leave(e):
    e.widget.config(image=e.widget.normal_image) # Đổi về ảnh thường

#  THIẾT KẾ GIAO DIỆN CHÍNH (phiên bản nâng cao) 
def create_main_window():
    app = tk.Tk()
    app.title("Chương Trình Nén Ảnh ")
    
    APP_WIDTH, APP_HEIGHT = 1152, 648 # <-- Kích thước mới
    app.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
    app.resizable(False, False)
    
    canvas = tk.Canvas(app, width=APP_WIDTH, height=APP_HEIGHT)
    canvas.pack(fill="both", expand=True)

    #  TẠO ẢNH NỀN 
    try:
        
        app.bg_image_pil = Image.open("background.jpg").resize((APP_WIDTH, APP_HEIGHT), Image.Resampling.LANCZOS)
        app.bg_image_tk = ImageTk.PhotoImage(app.bg_image_pil)
        canvas.create_image(0, 0, image=app.bg_image_tk, anchor="nw")
    except FileNotFoundError:
        app.bg_image_pil = None # Không có ảnh nền
        canvas.config(bg="#a2d2ff")

    #  TẠO ẢNH NỀN BÁN TRONG SUỐT CHO CÁC NÚT 
    # Đây là kỹ thuật "fake transparency"
    button_images = {}
    if app.bg_image_pil:
        # Xác định vị trí và kích thước của các nút
        btn_width, btn_height = 280, 50
        btn_positions = {
            "single": (APP_WIDTH/2, 280),
            "batch": (APP_WIDTH/2, 360)
        }
        
        for name, pos in btn_positions.items():
            x, y = pos
            # Cắt một miếng từ ảnh nền đúng vị trí của nút
            box = (x - btn_width/2, y - btn_height/2, x + btn_width/2, y + btn_height/2)
            box = tuple(map(int, box))
            bg_slice = app.bg_image_pil.crop(box)

            # Tạo lớp phủ màu đen bán trong suốt
            overlay = Image.new("RGBA", (btn_width, btn_height), (0, 0, 0, 80)) # 80/255 alpha ~30%
            overlay_hover = Image.new("RGBA", (btn_width, btn_height), (0, 0, 0, 40)) # Sáng hơn khi hover

            # Ghép lớp phủ lên miếng nền
            normal_img = Image.alpha_composite(bg_slice.convert("RGBA"), overlay)
            hover_img = Image.alpha_composite(bg_slice.convert("RGBA"), overlay_hover)

            # Chuyển thành ảnh Tkinter và lưu lại
            button_images[f"{name}_normal"] = ImageTk.PhotoImage(normal_img)
            button_images[f"{name}_hover"] = ImageTk.PhotoImage(hover_img)

    #  ĐẶT CÁC WIDGET LÊN CANVAS 
    try:
        icon_image = Image.open("icon.png").resize((100, 100), Image.Resampling.LANCZOS)
        app.icon_photo = ImageTk.PhotoImage(icon_image)
        canvas.create_image(APP_WIDTH/2, 100, image=app.icon_photo)
    except FileNotFoundError:
        canvas.create_text(APP_WIDTH/2, 100, text="[Image Compressor Icon]", fill="white", font=("Helvetica", 10))

    canvas.create_text(APP_WIDTH/2, 190, text="CHỌN CHỨC NĂNG", fill="white", font=("Helvetica", 18, "bold"))
    
    #  TẠO VÀ TÙY CHỈNH CÁC NÚT 
    single_button = tk.Button(app, text="Nén một ảnh", font=("Helvetica", 12, "bold"),
                              fg="white", relief=tk.FLAT, borderwidth=0, compound=tk.CENTER)
    
    batch_button = tk.Button(app, text="Nén nhiều ảnh", font=("Helvetica", 12, "bold"),
                             fg="white", relief=tk.FLAT, borderwidth=0, compound=tk.CENTER)
    
    # Áp dụng ảnh nền cho nút nếu có
    if button_images:
        single_button.config(image=button_images["single_normal"])
        batch_button.config(image=button_images["batch_normal"])
        # Lưu tham chiếu ảnh để không bị Python xóa mất
        single_button.normal_image = button_images["single_normal"]
        single_button.hover_image = button_images["single_hover"]
        batch_button.normal_image = button_images["batch_normal"]
        batch_button.hover_image = button_images["batch_hover"]
        
        single_button.bind("<Enter>", on_enter)
        single_button.bind("<Leave>", on_leave)
        batch_button.bind("<Enter>", on_enter)
        batch_button.bind("<Leave>", on_leave)
    
    # Đặt nút lên canvas
    canvas.create_window(APP_WIDTH/2, 280, window=single_button, width=btn_width, height=btn_height)
    canvas.create_window(APP_WIDTH/2, 360, window=batch_button, width=btn_width, height=btn_height)
    
    #  KHUNG LOG TRONG SUỐT VÀ CHỮ MÀU 
    log_bg_color = "#012a4a" # Màu xanh đen đậm, hòa lẫn vào nền
    log_fg_color = "#90e0ef" # Màu xanh cyan sáng cho chữ

    canvas.create_text(60, 420, text="Trạng thái xử lý:", fill="white", font=("Helvetica", 11, "italic"), anchor="w")
    log_area = scrolledtext.ScrolledText(app, wrap=tk.WORD,
                                         bg=log_bg_color,
                                         fg=log_fg_color,
                                         relief=tk.FLAT,
                                         borderwidth=0, # Bỏ viền
                                         insertbackground="white") # Màu con trỏ nhấp nháy
    
    canvas.create_window(APP_WIDTH/2, 530, window=log_area, width=APP_WIDTH-120, height=180)
    log_area.insert(tk.END, "Chào mừng bạn đến với chương trình nén ảnh!\n")

    # Cập nhật lệnh cho nút
    all_buttons = [single_button, batch_button]
    single_button.config(command=lambda: select_single_image(log_area, all_buttons))
    batch_button.config(command=lambda: select_multiple_images(log_area, all_buttons))
    
    app.mainloop()
#  BẮT ĐẦU CHẠY ỨNG DỤNG 
if __name__ == "__main__":
    create_main_window()