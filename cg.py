import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Tuple, List
import json
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class CenterOfGravityCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Merkezi Ağırlık Hesaplayıcı - Center of Gravity Calculator")
        self.root.geometry("1100x700")
        self.root.resizable(True, True)
        
        # Part names - 6 PARTS
        self.parts = ["Kabin", "Şase", "Alternatör", "Motor", "Egsoz", "Pano"]
        
        # Storage for input fields
        self.position_entries: Dict[str, tk.Entry] = {}
        self.weight_entries: Dict[str, tk.Entry] = {}
        
        # Storage for current calculation results
        self.last_calculation = None
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main container with two columns
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left panel for inputs
        left_panel = tk.Frame(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Right panel for visualization
        right_panel = tk.Frame(main_container, bg="#f8f9fa")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ====== LEFT PANEL ======
        
        # Title
        title_frame = tk.Frame(left_panel, bg="#2c3e50", pady=15)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame,
            text="Ağırlık Merkezi Hesaplayıcı",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#2c3e50"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Center of Gravity Calculator (6 Parts)",
            font=("Arial", 10),
            fg="#ecf0f1",
            bg="#2c3e50"
        )
        subtitle_label.pack()
        
        # Reference point info
        ref_frame = tk.Frame(left_panel, bg="#ecf0f1", pady=10)
        ref_frame.pack(fill=tk.X, pady=(10, 0))
        
        ref_label = tk.Label(
            ref_frame,
            text="📍 Referans Noktası: 0.00 mm (Reference Point)",
            font=("Arial", 10, "italic"),
            bg="#ecf0f1",
            fg="#34495e"
        )
        ref_label.pack()
        
        # Input frame
        input_frame = tk.LabelFrame(
            left_panel,
            text=" Parça Bilgileri - Part Information ",
            font=("Arial", 11, "bold"),
            padx=15,
            pady=10,
            bg="#ffffff"
        )
        input_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Headers
        headers = ["Parça\n(Part)", "Pozisyon (mm)\n(Position)", "Ağırlık (kg)\n(Weight)"]
        for col, header in enumerate(headers):
            header_label = tk.Label(
                input_frame,
                text=header,
                font=("Arial", 9, "bold"),
                bg="#3498db",
                fg="white",
                padx=8,
                pady=6
            )
            header_label.grid(row=0, column=col, padx=3, pady=3, sticky="ew")
        
        # Input rows for each part
        for idx, part in enumerate(self.parts, start=1):
            # Part name label
            part_label = tk.Label(
                input_frame,
                text=part,
                font=("Arial", 9),
                bg="#ffffff",
                anchor="w",
                padx=5
            )
            part_label.grid(row=idx, column=0, padx=3, pady=3, sticky="ew")
            
            # Position entry
            position_entry = tk.Entry(
                input_frame,
                font=("Arial", 9),
                justify="center",
                width=15
            )
            position_entry.grid(row=idx, column=1, padx=3, pady=3)
            self.position_entries[part] = position_entry
            
            # Weight entry
            weight_entry = tk.Entry(
                input_frame,
                font=("Arial", 9),
                justify="center",
                width=15
            )
            weight_entry.grid(row=idx, column=2, padx=3, pady=3)
            self.weight_entries[part] = weight_entry
        
        # Configure column weights
        for col in range(3):
            input_frame.grid_columnconfigure(col, weight=1)
        
        # Buttons frame
        button_frame = tk.Frame(left_panel, bg="#ffffff", pady=10)
        button_frame.pack(fill=tk.X)
        
        # Row 1: Calculate and Clear
        row1 = tk.Frame(button_frame, bg="#ffffff")
        row1.pack(fill=tk.X, pady=2)
        
        calculate_btn = tk.Button(
            row1,
            text="🧮 Hesapla (Calculate)",
            command=self.calculate_cog,
            font=("Arial", 10, "bold"),
            bg="#27ae60",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        calculate_btn.pack(side=tk.LEFT, padx=3, expand=True, fill=tk.X)
        
        clear_btn = tk.Button(
            row1,
            text="🗑️ Temizle (Clear)",
            command=self.clear_inputs,
            font=("Arial", 10, "bold"),
            bg="#e74c3c",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        clear_btn.pack(side=tk.LEFT, padx=3, expand=True, fill=tk.X)
        
        # Row 2: Save and Load
        row2 = tk.Frame(button_frame, bg="#ffffff")
        row2.pack(fill=tk.X, pady=2)
        
        save_config_btn = tk.Button(
            row2,
            text="💾 Yapılandırma Kaydet (Save Config)",
            command=self.save_configuration,
            font=("Arial", 10, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        save_config_btn.pack(side=tk.LEFT, padx=3, expand=True, fill=tk.X)
        
        load_config_btn = tk.Button(
            row2,
            text="📂 Yapılandırma Yükle (Load Config)",
            command=self.load_configuration,
            font=("Arial", 10, "bold"),
            bg="#9b59b6",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        load_config_btn.pack(side=tk.LEFT, padx=3, expand=True, fill=tk.X)
        
        # Row 3: Export
        row3 = tk.Frame(button_frame, bg="#ffffff")
        row3.pack(fill=tk.X, pady=2)
        
        export_btn = tk.Button(
            row3,
            text="📄 Sonuçları Dışa Aktar (Export Results)",
            command=self.export_results,
            font=("Arial", 10, "bold"),
            bg="#f39c12",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        export_btn.pack(side=tk.LEFT, padx=3, expand=True, fill=tk.X)
        
        # Result frame
        self.result_frame = tk.LabelFrame(
            left_panel,
            text=" Sonuç - Result ",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=10,
            bg="#ffffff"
        )
        self.result_frame.pack(pady=(0, 10), fill=tk.X)
        
        self.result_label = tk.Label(
            self.result_frame,
            text="Değerleri girin ve hesapla butonuna basın\nEnter values and press calculate",
            font=("Arial", 9),
            bg="#ffffff",
            fg="#7f8c8d",
            justify="center"
        )
        self.result_label.pack()
        
        # ====== RIGHT PANEL - VISUALIZATION ======
        
        viz_title = tk.Label(
            right_panel,
            text="📊 Görsel Diyagram (Visual Diagram)",
            font=("Arial", 12, "bold"),
            bg="#f8f9fa",
            fg="#2c3e50"
        )
        viz_title.pack(pady=10)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(6, 8), dpi=100, facecolor='#f8f9fa')
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Initial empty plot
        self.update_visualization(None)
    
    def calculate_cog(self):
        try:
            total_weight = 0.0
            weighted_sum = 0.0
            part_data = []
            
            # Collect and validate input data
            for part in self.parts:
                position_str = self.position_entries[part].get().strip()
                weight_str = self.weight_entries[part].get().strip()
                
                if not position_str or not weight_str:
                    messagebox.showerror(
                        "Hata - Error",
                        f"Lütfen {part} için tüm değerleri girin\nPlease enter all values for {part}"
                    )
                    return
                
                try:
                    position = float(position_str)
                    weight = float(weight_str)
                except ValueError:
                    messagebox.showerror(
                        "Hata - Error",
                        f"{part} için geçersiz sayı formatı\nInvalid number format for {part}"
                    )
                    return
                
                if weight < 0:
                    messagebox.showerror(
                        "Hata - Error",
                        f"{part} ağırlığı negatif olamaz\nWeight cannot be negative for {part}"
                    )
                    return
                
                part_data.append((part, position, weight))
                total_weight += weight
                weighted_sum += position * weight
            
            if total_weight == 0:
                messagebox.showerror(
                    "Hata - Error",
                    "Toplam ağırlık sıfır olamaz\nTotal weight cannot be zero"
                )
                return
            
            # Calculate center of gravity
            cog = weighted_sum / total_weight
            
            # Store calculation results
            self.last_calculation = {
                'parts': part_data,
                'total_weight': total_weight,
                'total_moment': weighted_sum,
                'cog': cog,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Display detailed results
            result_text = f"{'='*50}\n"
            result_text += f"HESAPLAMA DETAYLARI - CALCULATION DETAILS\n"
            result_text += f"{'='*50}\n\n"
            
            for part, position, weight in part_data:
                moment = position * weight
                result_text += f"{part:12s} | {position:8.2f} mm | {weight:7.2f} kg\n"
            
            result_text += f"\n{'-'*50}\n"
            result_text += f"TOPLAM (Total): {total_weight:.2f} kg\n"
            result_text += f"{'-'*50}\n\n"
            result_text += f"🎯 AĞIRLIK MERKEZİ (CoG):\n"
            result_text += f"   {cog:.2f} mm\n"
            result_text += f"{'='*50}"
            
            # Update result label
            self.result_label.config(
                text=result_text,
                font=("Courier", 8),
                fg="#2c3e50",
                justify="left",
                bg="#d5f4e6"
            )
            
            # Update visualization
            self.update_visualization(self.last_calculation)
            
            messagebox.showinfo(
                "Başarılı - Success",
                f"Hesaplama tamamlandı!\n\n"
                f"Ağırlık Merkezi: {cog:.2f} mm\n"
                f"Toplam Ağırlık: {total_weight:.2f} kg"
            )
            
        except Exception as e:
            messagebox.showerror(
                "Hata - Error",
                f"Hesaplama hatası:\n{str(e)}"
            )
    
    def update_visualization(self, calculation_data):
        """Update the visual diagram with calculation results"""
        self.fig.clear()
        
        if calculation_data is None:
            # Show empty state
            ax = self.fig.add_subplot(111)
            ax.text(0.5, 0.5, 'Hesaplama sonuçlarını görmek için\nveri girin ve hesapla butonuna basın\n\nEnter data and calculate\nto see visualization',
                    ha='center', va='center', fontsize=11, color='#7f8c8d',
                    transform=ax.transAxes)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            self.canvas.draw()
            return
        
        parts = calculation_data['parts']
        cog = calculation_data['cog']
        
        # Create two subplots
        ax1 = self.fig.add_subplot(211)
        ax2 = self.fig.add_subplot(212)
        
        # Subplot 1: Position diagram
        positions = [p[1] for p in parts]
        weights = [p[2] for p in parts]
        names = [p[0] for p in parts]
        
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        
        # Draw reference line
        ax1.axvline(x=0, color='black', linestyle='--', linewidth=2, label='Referans (Reference)', alpha=0.7)
        
        # Draw parts
        for i, (name, pos, weight) in enumerate(parts):
            # Draw part position
            ax1.scatter(pos, i, s=weight*2, color=colors[i], alpha=0.7, edgecolors='black', linewidth=2, zorder=3)
            ax1.text(pos, i+0.3, f'{name}\n{pos:.0f}mm\n{weight:.1f}kg', 
                    ha='center', va='bottom', fontsize=8, fontweight='bold')
        
        # Draw CoG
        ax1.axvline(x=cog, color='red', linestyle='-', linewidth=3, label=f'CoG: {cog:.2f}mm', alpha=0.8)
        ax1.scatter(cog, -1, s=500, color='red', marker='*', edgecolors='darkred', 
                   linewidth=2, zorder=5, label='Ağırlık Merkezi')
        
        ax1.set_xlabel('Pozisyon (mm) - Position', fontsize=10, fontweight='bold')
        ax1.set_ylabel('Parçalar - Parts', fontsize=10, fontweight='bold')
        ax1.set_title('Parça Pozisyonları ve Ağırlık Merkezi\nPart Positions and Center of Gravity', 
                     fontsize=11, fontweight='bold', pad=10)
        ax1.legend(loc='upper right', fontsize=8)
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(-2, len(parts))
        
        # Subplot 2: Weight distribution bar chart
        ax2.barh(names, weights, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        ax2.set_xlabel('Ağırlık (kg) - Weight', fontsize=10, fontweight='bold')
        ax2.set_ylabel('Parçalar - Parts', fontsize=10, fontweight='bold')
        ax2.set_title('Ağırlık Dağılımı - Weight Distribution', fontsize=11, fontweight='bold', pad=10)
        ax2.grid(True, alpha=0.3, axis='x')
        
        # Add weight labels on bars
        for i, (name, weight) in enumerate(zip(names, weights)):
            ax2.text(weight, i, f'  {weight:.1f} kg', va='center', fontsize=9, fontweight='bold')
        
        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()
    
    def save_configuration(self):
        """Save current configuration to JSON file"""
        try:
            config_data = {
                'parts': {}
            }
            
            # Collect current values
            for part in self.parts:
                position = self.position_entries[part].get().strip()
                weight = self.weight_entries[part].get().strip()
                
                if position and weight:
                    config_data['parts'][part] = {
                        'position': float(position),
                        'weight': float(weight)
                    }
            
            if not config_data['parts']:
                messagebox.showwarning(
                    "Uyarı - Warning",
                    "Kaydedilecek veri yok\nNo data to save"
                )
                return
            
            # Add metadata
            config_data['saved_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            config_data['version'] = "1.0"
            
            # Open save dialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=f"cog_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, indent=4, ensure_ascii=False)
                
                messagebox.showinfo(
                    "Başarılı - Success",
                    f"Yapılandırma kaydedildi:\n{filename}"
                )
        
        except Exception as e:
            messagebox.showerror(
                "Hata - Error",
                f"Kaydetme hatası:\n{str(e)}"
            )
    
    def load_configuration(self):
        """Load configuration from JSON file"""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Yapılandırma Dosyası Seç - Select Configuration File"
            )
            
            if not filename:
                return
            
            with open(filename, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # Clear current inputs
            self.clear_inputs()
            
            # Load values
            if 'parts' in config_data:
                for part, values in config_data['parts'].items():
                    if part in self.position_entries:
                        self.position_entries[part].insert(0, str(values['position']))
                        self.weight_entries[part].insert(0, str(values['weight']))
            
            saved_at = config_data.get('saved_at', 'Unknown')
            messagebox.showinfo(
                "Başarılı - Success",
                f"Yapılandırma yüklendi!\n\nKayıt tarihi: {saved_at}"
            )
        
        except Exception as e:
            messagebox.showerror(
                "Hata - Error",
                f"Yükleme hatası:\n{str(e)}"
            )
    
    def export_results(self):
        """Export calculation results to text file"""
        if self.last_calculation is None:
            messagebox.showwarning(
                "Uyarı - Warning",
                "Önce hesaplama yapmalısınız\nYou must calculate first"
            )
            return
        
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"cog_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
            
            if not filename:
                return
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("AĞIRLIK MERKEZİ HESAPLAMA RAPORU\n")
                f.write("CENTER OF GRAVITY CALCULATION REPORT\n")
                f.write("="*70 + "\n\n")
                
                f.write(f"Tarih (Date): {self.last_calculation['timestamp']}\n")
                f.write(f"Referans Noktası (Reference Point): 0.00 mm\n\n")
                
                f.write("-"*70 + "\n")
                f.write(f"{'Parça (Part)':<20} {'Pozisyon (mm)':<20} {'Ağırlık (kg)':<20} {'Moment':<15}\n")
                f.write("-"*70 + "\n")
                
                for part, position, weight in self.last_calculation['parts']:
                    moment = position * weight
                    f.write(f"{part:<20} {position:<20.2f} {weight:<20.2f} {moment:<15.2f}\n")
                
                f.write("-"*70 + "\n")
                f.write(f"{'TOPLAM (Total)':<20} {'':<20} {self.last_calculation['total_weight']:<20.2f} {self.last_calculation['total_moment']:<15.2f}\n")
                f.write("-"*70 + "\n\n")
                
                f.write("SONUÇ (RESULT):\n")
                f.write(f"Ağırlık Merkezi (Center of Gravity): {self.last_calculation['cog']:.2f} mm\n")
                f.write(f"Toplam Ağırlık (Total Weight): {self.last_calculation['total_weight']:.2f} kg\n")
                f.write(f"Toplam Moment (Total Moment): {self.last_calculation['total_moment']:.2f} kg·mm\n\n")
                
                f.write("="*70 + "\n")
                f.write("Hesaplama Formülü (Calculation Formula):\n")
                f.write("CoG = Σ(position × weight) / Σ(weight)\n")
                f.write("="*70 + "\n")
            
            messagebox.showinfo(
                "Başarılı - Success",
                f"Sonuçlar dışa aktarıldı:\n{filename}"
            )
        
        except Exception as e:
            messagebox.showerror(
                "Hata - Error",
                f"Dışa aktarma hatası:\n{str(e)}"
            )
    
    def clear_inputs(self):
        """Clear all input fields and results"""
        for entry in self.position_entries.values():
            entry.delete(0, tk.END)
        for entry in self.weight_entries.values():
            entry.delete(0, tk.END)
        
        self.result_label.config(
            text="Değerleri girin ve hesapla butonuna basın\nEnter values and press calculate",
            font=("Arial", 9),
            bg="#ffffff",
            fg="#7f8c8d"
        )
        
        self.last_calculation = None
        self.update_visualization(None)

def main():
    root = tk.Tk()
    app = CenterOfGravityCalculator(root)
    root.mainloop()

if __name__ == "__main__":
    main()