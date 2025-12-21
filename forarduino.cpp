#include <Servo.h>

Servo myservo1;
Servo myservo2;


int side_ang = 90;
int updown_ang = 90;
char servoinp1[10];

void setup() {
  Serial.begin(9600);
  myservo1.attach(8);
  myservo2.attach(9);
}

char get_char() {
  int c = Serial.read();
  for(; c == -1; c = Serial.read());
  return c;
}


void loop() {
  //приём пакета
  if (get_char() == '#'){
    char chr = get_char();
    int i = 0;

    while (chr != ','){
      servoinp1[i++] = chr;
      chr = get_char();
    }
    servoinp1[i] = '\0';
    side_ang = atoi(servoinp1);

    i = 0;
    chr = get_char();
    while (chr != '.'){
      servoinp1[i++] = chr;
      chr = get_char();
    }
    servoinp1[i] = '\0';
    updown_ang = atoi(servoinp1);

    myservo1.write(side_ang);
    myservo2.write(updown_ang);
  }
}
