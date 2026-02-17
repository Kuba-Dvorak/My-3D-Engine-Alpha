import tkinter
import time
import random
import math
import weakref

render_distance = 50


def rgb(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"


def find_smallest(my_list):
    minumum = my_list[0]
    for my_instance in my_list:
        if my_instance <= minumum:
            minumum = my_instance
    return minumum


class Object:
    instances = weakref.WeakSet()

    def __init__(self,x,z,y,size_x,size_z,size_y,color):
        self.x = x
        self.y = y
        self.z = z
        self.size_x = size_x
        self.size_z = size_z
        self.size_y = size_y
        self.color = rgb(color[0],color[1],color[2])
        self.bounderies = []
        self.centre = [self.x+self.size_x/2,self.y+self.size_y/2,self.z+self.size_z/2]
        self.ball_out_radius = (math.sqrt((math.sqrt(self.size_x**2+self.size_y**2))**2+self.size_z**2))/2
        self.ball_in_radius = find_smallest(my_list=[self.size_x,self.size_y,self.size_z])/2
        self.instances.add(self)
        
    def passing(self,x,y,z):
        if self.x < x < self.x+self.size_x:
            if self.y < y < self.y + self.size_y:
                if self.z < z < self.z + self.size_z:
                    return True, self.color
        return False, rgb(r=0,g=0,b=255)


class Ray:
    def __init__(self,angle_z,angle_y,x,y,z):
        global render_distance
        self.render_distance = render_distance
        self.angle_z = angle_z
        self.angle_y = angle_y
        self.x = x
        self.y = y
        self.z = z
        self.dx = math.cos(self.angle_z) * math.sin(self.angle_y)
        self.dy = math.sin(self.angle_z) * math.sin(self.angle_y)
        self.dz = math.sin(self.angle_y)

    def look(self):
        for i in range(self.render_distance):
            self.x += self.dx
            self.y += self.dy
            self.z += self.dz
            for instance in Object.instances:
                returnable = instance.passing(x=self.x,y=self.y,z=self.z)
                if returnable[0]:
                    return returnable[1]
        return rgb(r=0,g=0,b=255)


class Player:
    def __init__(self,fov):
        self.x = 0
        self.y = 0
        self.z = 0
        self.angle_z = 0
        self.angle_y = 0
        self.fov = fov
        self.screen_width = 1920
        self.screen_height = 1000

    def camera(self):
        global image
        for j in range(self.fov):
            for i in range(self.fov):
                our_ray = Ray(x=self.x,y=self.y,z=self.z,angle_z=self.angle_z + math.radians(i - self.fov / 2),angle_y=self.angle_y + math.radians(j - self.fov / 2))
                color = our_ray.look()
                if color == "#0000ff":
                    continue
                pixel_w = self.screen_width/self.fov
                pixel_h = self.screen_height / self.fov
                screen_x = i * pixel_w
                screen_y = j * pixel_h
                image.create_rectangle(screen_x, screen_y,screen_x + pixel_w, screen_y + pixel_h,fill=color, outline="")


root = tkinter.Tk()
root.title("Engine")

player = Player(fov=50)
ground = Object(x=-50,z=10,y=-50,size_z=5,size_y=100,size_x=100,color=[20,150,10])
stromy = []

for i in range(3):
    loc_x = random.randint(-15,10)
    loc_y = random.randint(-15,10)
    stromy.append(Object(x=loc_x,z=0,y=loc_y,size_z=5,size_y=2,size_x=2,color=[105, 84, 31]))
    stromy.append(Object(x=loc_x, z=0, y=loc_y, size_z=2, size_y=4, size_x=4, color=[51, 102, 50]))


def key_press(event):
    if event.keysym == "w":
        player.x += math.cos(player.angle_z)
        player.y += math.sin(player.angle_z)
    elif event.keysym == "s":
        player.x -= math.cos(player.angle_z)
        player.y -= math.sin(player.angle_z)
    elif event.keysym == "a":
        player.x -= math.sin(player.angle_z)
        player.y -= math.cos(player.angle_z)
    elif event.keysym == "d":
        player.x += math.sin(player.angle_z)
        player.y += math.cos(player.angle_z)
    elif event.keysym == "space":
        player.z -= 1
    elif event.keysym == "Shift_L":
        player.z += 1
    elif event.keysym == "Up":
        if player.angle_y <= 1:
            player.angle_y -= 0.1
    elif event.keysym == "Down":
        if player.angle_y >= -1:
            player.angle_y += 0.1
    elif event.keysym == "Left":
        player.angle_z -= 0.1
    elif event.keysym == "Right":
        player.angle_z += 0.1

root.bind("<KeyPress>", key_press)
image = tkinter.Canvas(root, width=1920, height=1000,bg="#0000ff")
image.pack()


def loop():
    print(player.z)
    print(player.angle_y)
    print(player.angle_z)
    image.delete("all")
    player.camera()
    root.after(64, loop)

loop()
root.mainloop()
