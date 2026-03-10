import tkinter as tk
from tkinter import filedialog

from PIL import Image, ImageTk
import numpy as np
class StegoApp:
    SEED = 68694
    rng = np.random.default_rng(SEED)

    def __init__(self,root):
        self.root = root
        self.root.title = ("Stego App")
        self.root.geometry("800x600")

        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=0)
        self.root.rowconfigure((0,1,2), weight = 1)

        self.top_image = None
        self.bottom_image = None
        self.combined_image = None

        self.aligned_top_matrix = None
        self.aligned_bottom_matrix = None


        self.image_to_decode = None
        self.decoded_image = None

        self.build_ui()


    def build_ui(self):
        
        tk.Label(self.root, text="Steganography Encoder/Decoder", font=("Helvetica", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(10, 5))
        self.lbl_top = tk.Label(self.root, text="This will be your shown image (no image loaded)",bg = "#e0e0e0",relief="sunken")
        self.lbl_top.grid(row=1,column=0,padx=10,pady=10,sticky="nsew")

        self.import_frame = tk.Frame(self.root)
        self.import_frame.grid(row=1, column=1, columnspan=1, pady=10)
        

        self.btn_top = tk.Button(self.import_frame,text="Import Shown Image",command=lambda:self.import_image("top"))
        self.btn_top.pack(side=tk.LEFT, padx=5)

        self.lbl_bottom = tk.Label(self.root, text="This will be your hidden image (no image loaded)",bg = "#e0e0e0",relief="sunken")
        self.lbl_bottom.grid(row=2,column=0,padx=10,pady=10,sticky="nsew")

        

        


        self.bit_slider_var = tk.IntVar(value=3)

        self.slider_frame = tk.Frame(self.root)
        self.slider_frame.grid(row=2, column=1, columnspan=1, pady=10)

        self.btn_bottom = tk.Button(self.import_frame,text="Import Hidden Image",command=lambda:self.import_image("bottom"))
        self.btn_bottom.pack(side=tk.LEFT, padx=5)
        tk.Label(self.slider_frame, text="Bits to replace (1-7):").pack(side=tk.LEFT, padx=5)

        self.bit_slider = tk.Scale(self.slider_frame, from_=1, to=7, orient=tk.HORIZONTAL, variable=self.bit_slider_var,command=self.on_slider_change)
        self.bit_slider.pack(side=tk.LEFT, padx=5)

        self.use_seed_var = tk.BooleanVar(value=False)
        self.chk_seed = tk.Checkbutton(self.slider_frame, text="Cryptographic Scatter", variable=self.use_seed_var,command=self.on_slider_change)
        self.chk_seed.pack(side=tk.LEFT, padx=15)


        self.lbl_result = tk.Label(self.root, text="Resulting Image",bg = "#c0ecc0",relief="sunken")
        self.lbl_result.grid(row=3,column=0,padx=10,pady=10,sticky="ew")

        self.btn_download = tk.Button(self.root, text="Download Result",command=self.download_image,state=tk.DISABLED)
        self.btn_download.grid(row=3,column=1,padx=10,pady=10,sticky="ew")


        tk.Frame(self.root, height=3, bg="gray").grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

        self.decode_control_frame = tk.Frame(self.root)
        self.decode_control_frame.grid(row=6, column=1, columnspan=1, pady=5)

        self.btn_import_decode = tk.Button(self.decode_control_frame, text="Import Image to Decode", command=self.import_decode_image)
        self.btn_import_decode.pack(side=tk.LEFT, padx=10)

        self.decode_slider_var = tk.IntVar(value=3)
        tk.Label(self.decode_control_frame, text="Bits to decode:").pack(side=tk.LEFT, padx=5)
        self.decode_slider = tk.Scale(self.decode_control_frame, from_=1, to=7, orient=tk.HORIZONTAL, variable=self.decode_slider_var, command=self.on_decode_change)
        self.decode_slider.pack(side=tk.LEFT, padx=5)

        self.decode_seed_var = tk.BooleanVar(value=False)
        self.chk_decode_seed = tk.Checkbutton(self.decode_control_frame, text="Unscramble (Use if the image was scattered)", variable=self.decode_seed_var,command=self.on_decode_change)
        self.chk_decode_seed.pack(side=tk.LEFT, padx=15)

        self.lbl_decoded = tk.Label(self.root, text="Decoded Image Appears Here", bg="#e0cee0", relief="sunken")
        self.lbl_decoded.grid(row=6, column=0, padx=10, pady=10, sticky="nsew")

        self.btn_download_decoded = tk.Button(self.root, text="Download Decoded", command=self.download_decoded_image, state=tk.DISABLED)
        self.btn_download_decoded.grid(row=8, column=1, padx=10, pady=10, sticky="ew")

        self.root.rowconfigure((0, 1, 3, 6), weight=1)
        self.root.geometry("800x800")

    
    def import_image(self, target):
        file_path = filedialog.askopenfilename(title=f"Select {target.upper()} Image", filetypes=[("Image Files", "*.png *.bmp *.jpg *.jpeg")])
        
        if not file_path:
            return # the user didnt select a path
        
        self.aligned_top_matrix = None
        self.aligned_bottom_matrix = None
        img = Image.open(file_path)
        if target == "top":
            self.top_image = img
            self.display_image(self.top_image, self.lbl_top, "photo_top")
        elif target == "bottom":
            self.bottom_image = img
            self.display_image(self.bottom_image, self.lbl_bottom, "photo_bottom")

        self.check_ready_state()
    
    def check_ready_state(self):
        if self.top_image and self.bottom_image:
            use_seed = self.use_seed_var.get()
            n_bits = self.bit_slider_var.get()
            if self.aligned_top_matrix is None or self.aligned_bottom_matrix is None:
                self.lbl_result.config(text="Processing and aligning images...")
                self.root.update()
                top_matrix, bottom_matrix = self.align_images()
            if top_matrix is not None and bottom_matrix is not None:
                combined_matrix = self.encode(top_matrix,bottom_matrix,n_bits,use_seed)
                self.combined_image = Image.fromarray(combined_matrix)
                self.display_image(self.combined_image, self.lbl_result, "photo_result")

                self.btn_download.config(state=tk.NORMAL)
                self.lbl_result.config(text="Download")

    def download_image(self):
        if not self.combined_image:
            return

        save_path = filedialog.asksaveasfilename(title="Save Resulting Image",defaultextension=".png",filetypes=[("PNG Image", "*.png"), ("BMP Image", "*.bmp")])
        
        if save_path:
            self.combined_image.save(save_path)
            self.lbl_result.config(text=f"Saved to: {save_path.split('/')[-1]}")

    def align_images(self):
        if not self.top_image or not self.bottom_image:
            return None, None
        top_rgb = self.top_image.convert('RGB')
        bottom_rgb = self.bottom_image.convert('RGB')

        target_size = top_rgb.size
        bottom_resized = bottom_rgb.resize(target_size, Image.Resampling.LANCZOS)

        top_matrix = np.array(top_rgb)
        bottom_matrix = np.array(bottom_resized)

        return top_matrix, bottom_matrix


    def display_image(self, pil_image, label_widget, ref_name):
        display_img = pil_image.copy()

        display_img.thumbnail((200, 200))

        tk_photo = ImageTk.PhotoImage(display_img)

        setattr(self, ref_name, tk_photo)

        label_widget.config(image=tk_photo, text="")

    def on_slider_change(self, event=None):
        if self.top_image and self.bottom_image:
            self.check_ready_state()

    def encode(self,top_matrix, bottom_matrix, n_bits,use_seed):
        top_matrix = top_matrix.astype(np.uint8)
        bottom_matrix = bottom_matrix.astype(np.uint8)
        mask = np.uint8(255) << np.uint8(n_bits)
        cleared_top = top_matrix & mask
        shifted_bottom = bottom_matrix >> np.uint8(8 - n_bits)

        if use_seed:
            flat_bottom = shifted_bottom.flatten()
            rng = np.random.default_rng(self.SEED)
            permutation = rng.permutation(flat_bottom.size)
            scrambled_bottom = flat_bottom[permutation]
            shifted_bottom = scrambled_bottom.reshape(shifted_bottom.shape)


        
        combined_matrix = cleared_top | shifted_bottom
        return combined_matrix
    
    def import_decode_image(self):
        file_path = filedialog.askopenfilename(title="Select Image to Decode", filetypes=[("Image Files", "*.png *.bmp *.jpg *.jpeg")])
        if not file_path:
            return 
            
        self.image_to_decode = Image.open(file_path)
        self.lbl_decoded.config(text="Extracting data...")
        self.root.update()
        self.process_decode()

    def on_decode_change(self, event=None):
        if self.image_to_decode:
            self.process_decode()

    def process_decode(self):
        n_bits = self.decode_slider_var.get()
        use_seed = self.decode_seed_var.get()
        decode_matrix = np.array(self.image_to_decode.convert('RGB'))
        decoded_matrix = self.decode(decode_matrix, n_bits, use_seed)

        self.decoded_image = Image.fromarray(decoded_matrix)
        self.display_image(self.decoded_image, self.lbl_decoded, "photo_decoded")
        self.btn_download_decoded.config(state=tk.NORMAL)


    def download_decoded_image(self):
        if not self.decoded_image:
            return
        save_path = filedialog.asksaveasfilename(title="Save Decoded Image", defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("BMP Image", "*.bmp")])
        if save_path:
            self.decoded_image.save(save_path)
            print(f"Decoded image saved to: {save_path}")

    def decode(self, encoded_matrix, n_bits, use_seed=False):
        encoded_matrix = encoded_matrix.astype(np.uint8)

        mask = np.uint8((1<<n_bits)-1)
        extracted_bits = encoded_matrix & mask

        if use_seed:
            flat_extracted = extracted_bits.flatten()
            rng = np.random.default_rng(self.SEED)

            permutation = rng.permutation(flat_extracted.size)

            unscrambled_flat = np.empty_like(flat_extracted)
            unscrambled_flat[permutation] = flat_extracted

            extracted_bits = unscrambled_flat.reshape(extracted_bits.shape)

        decoded_matrix = extracted_bits << np.uint8(8 - n_bits)
        return decoded_matrix


if __name__ == "__main__":
    root = tk.Tk()
    a = StegoApp(root)
    root.mainloop()