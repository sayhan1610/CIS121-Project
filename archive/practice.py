'''
import random

#my_file = open("file_name.ext", "r/w")        the format, name of the file, the type of file it is, is it a read or write file

my_file = open("Numbers.txt", "w")

#add to the file
#replacing the file is the default behavior

#lets add 100 random numbers with those numbers being between 10 and 1500 to the file
my_numbers = []
for count in range(100):
    random_number = random.randint(10,1500)
    my_file.write( str(random_number) + "\n")
    my_numbers.append(random_number)
'''
my_file = open("Numbers.txt", "r")
data = my_file.readlines()


def find_average(numbers):
    count = 0
    final = 0
    for number in numbers:
        count = count + 1
        final = final + int(number)
    average = final / count
    return average

print(find_average(data))
