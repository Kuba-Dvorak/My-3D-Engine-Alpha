import tkinter
import time
import random
import math
import weakref

render_distance = 50


def rgb(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"


def absolute_value_vector(A):
    return math.sqrt(A[0]**2+A[1]**2+A[2]**2)


def distance_between_two_objects(A, B):
    dx = A[0] - B[0]
    dy = A[1] - B[1]
    dz = A[2] - B[2]
    return math.sqrt(dx ** 2 + dy ** 2 + dz ** 2)


def unitcircle(A, B):
    dx = A[0] - B[0]
    dy = A[1] - B[1]
    dz = A[2] - B[2]
    c = math.sqrt(dx ** 2 + dy ** 2 + dz ** 2)
    return [dx/c,dy/c,dz/c]


def find_smallest(my_list):
    minumum = 0
    if len(my_list) > 0:
        minumum = my_list[0]
    for my_instance in my_list:
        if my_instance <= minumum:
            minumum = my_instance
    return minumum


class Object:
    instances = weakref.WeakSet()

    def __init__(self,x,z,y,size,color):
        self.x = x
        self.y = y
        self.z = z
        self.size = size
        self.color = rgb(color[0],color[1],color[2])
        self.bounderies = []
        self.centre = [self.x+self.size/2,self.y+self.size/2,self.z+self.size/2]
        self.ball_out_radius = absolute_value_vector(A=[size/2,size/2,size/2])
        self.ball_in_radius = size/2
        self.instances.add(self)


class Ray:
    def __init__(self,angle_z,angle_y,x,y,z):
        global render_distance
        self.render_distance = render_distance
        self.angle_z = angle_z
        self.angle_y = angle_y
        self.x = x
        self.y = y
        self.z = z
        self.pos = [self.x,self.y,self.z]
        self.dx = math.cos(self.angle_z) * math.cos(self.angle_y)
        self.dy = math.sin(self.angle_z) * math.cos(self.angle_y)
        self.dz = math.sin(self.angle_y)
        self.v1 = [self.dx,self.dy,self.dz]

    def look(self):
        our_meters = []
        for instance in Object.instances:
            v2 = unitcircle(B=self.pos,A=instance.centre)
            cos_angle = (self.v1[0] * v2[0]) + (self.v1[1] * v2[1]) + (self.v1[2] * v2[2])
            if cos_angle > 0:
                our_meter = cos_angle * distance_between_two_objects(A=self.pos,B=instance.centre)
                if find_smallest(my_list=our_meters) <= our_meter:
                    point = [self.x+self.v1[0]*our_meter,self.y+self.v1[1]*our_meter,self.z+self.v1[2]*our_meter]
                    if distance_between_two_objects(A=point,B=instance.centre) <= instance.ball_out_radius:
                        our_meters.append(our_meter)
                        if instance.x < point[0] < instance.x + instance.size:
                            if instance.y < point[1] < instance.y + instance.size:
                                if instance.z < point[2] < instance.z + instance.size:
                                    return instance.color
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
ground = Object(x=-50,z=10,y=-50,size=5,color=[20,150,10])
block = Object(x=10,z=0,y=15,size=10,color=[20,150,10])
stromy = []

for i in range(3):
    loc_x = random.randint(-15,10)
    loc_y = random.randint(-15,10)
    stromy.append(Object(x=loc_x,z=0,y=loc_y,size=5,color=[105, 84, 31]))
    stromy.append(Object(x=loc_x, z=0, y=loc_y, size=5, color=[51, 102, 50]))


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
        if player.angle_y <= -1:
            player.angle_y -= 0.1
    elif event.keysym == "Down":
        if player.angle_y >= 1:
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
