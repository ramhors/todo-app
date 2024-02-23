import turtle

# Create a canvas instance
myturtle = turtle.Turtle()

# Start a canvas to certain coordinate
myturtle.penup()
myturtle.goto(10, 10)

myturtle.pendown()
myturtle.forward(100)
myturtle.left(90)  # Turn 90 Degree left
myturtle.forward(200)
myturtle.left(90)
myturtle.forward(100)
myturtle.left(90)
myturtle.forward(200)


# Keep the window open
turtle.done()
