import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import customtkinter as ctk

class RealTimeChart(ctk.CTkFrame):
    def __init__(self, master, title, ylabel, color="blue", **kwargs):
        super().__init__(master, **kwargs)
        
        self.title = title
        self.color = color
        self.x_data = list(range(60)) # Last 60 updates
        self.y_data = [0] * 60
        
        self.figure = Figure(figsize=(5, 3), dpi=100)
        self.figure.patch.set_facecolor('#2b2b2b') # Dark theme bg
        
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('#2b2b2b')
        self.ax.tick_params(axis='x', colors='white')
        self.ax.tick_params(axis='y', colors='white')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('#2b2b2b') 
        self.ax.spines['right'].set_color('#2b2b2b')
        self.ax.spines['left'].set_color('white')
        
        self.ax.set_title(title, color='white')
        self.ax.set_ylabel(ylabel, color='white')
        self.ax.set_ylim(0, 100)
        
        self.line, = self.ax.plot(self.x_data, self.y_data, color=self.color)
        
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_data(self, new_value):
        self.y_data.pop(0)
        self.y_data.append(new_value)
        
        self.line.set_ydata(self.y_data)
        
        # Adjust Y limit dynamically if needed, but for % it's 0-100
        # self.ax.relim()
        # self.ax.autoscale_view(True,True,True)
        
        self.canvas.draw()
