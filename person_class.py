
class People:
    def __init__(self, Name, Tech_Id):
        self.name = Name
        self.Tech_Id = Tech_Id

class Add_People:
    def __init__(self, start, person_list = {}):
        self.start = start
        self.person_list = person_list
    
    def add_person(self, person):
        self.person_list[person.name] = person.Tech_Id

    def get_people(self):
        return self.person_list

    def check_person(self, test_person):
        count = 0
        for name in self.person_list:
            if name == test_person:
                count = count+1
        if count == 0:
            return "person not found"
        else:
            return "person is in database"
    def add_warning(self, name):
        Warnings_see = open("Warnings.txt", "r")
        found = 0
        lines = ""
#check if a person exists
        for line in Warnings_see:
            temporary = ""
            for letter in line:
                if letter == ",":
                    break
                else:
                    temporary = temporary + letter
            if temporary == name:
                found = 1
        Warnings_see.close()
#if person exists, increase their number
        if found == 1:
            Warnings_see = open("Warnings.txt", "r")

            for line in Warnings_see:
                temporary = ""
                number2 = ""
                comma = 0

                for letter in line:
                    if letter == ",":
                        comma = 1
                    elif comma == 0:
                        temporary = temporary + letter
                    else:
                        number2 = number2 + letter

                if temporary == name:
                    new_number = int(number2) + 1
                    lines = lines + temporary + "," + str(new_number) + "\n"
                else:
                    lines = lines + line

            Warnings_see.close()

        #if person doesn't exist, add them with 1 warning
        else:
            Warnings_see = open("Warnings.txt", "r")

            for line in Warnings_see:
                lines = lines + line

            Warnings_see.close()

            lines = lines + name + ",1\n"

        #rewrite the file
        Warnings_add = open("Warnings.txt", "w")
        Warnings_add.write(lines)
        Warnings_add.close()
                
    def see_warnings(self,name):
        Warnings_see = open("Warnings.txt", "r")
        for line in Warnings_see:
            comma = 0
            temporary = ""
            warnings = ""
            for letter in line:
                if letter == ",":
                    comma = 1
                elif comma == 0:
                    temporary = temporary + letter
                else:
                    if letter == ",":
                        pass
                    else:
                        warnings = warnings + letter
            if temporary == name:
                Warnings_see.close()
                return f"{name} has {int(warnings)} warnings."
        Warnings_see.close()
        return f"{name} has no warnings."







        
person1 = People("Marco", 1234567890)
person2 = People("Kento", 4563478234)
person3 = People("Sayhan", 6748394653)

people = Add_People("this_time")

people.add_person(person1)
people.add_person(person2)
people.add_person(person3)

print(people.get_people())

#people.add_warning("Marco")
#people.add_warning("Kento")
#people.add_warning("Marco")
print(people.see_warnings("Marco"))
print(people.see_warnings("Kento"))
print(people.see_warnings("Sayhan"))