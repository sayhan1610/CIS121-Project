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




        
person1 = People("Marco", 1234567890)
person2 = People("Kento", 4563478234)
person3 = People("Sayhan", 6748394653)

people = Add_People("this_time")

people.add_person(person1)
people.add_person(person2)
people.add_person(person3)

print(people.get_people())