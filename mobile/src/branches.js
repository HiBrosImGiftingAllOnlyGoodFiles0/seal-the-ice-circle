// Epilogue checkpoints share the same interaction and save system as the main story.
export const endingNames = {
 sand:'Песчинки|Grains of Sand', untilted:'UNTILTED|UNTILTED',
 dawn:'Разомкнутый круг|The Circle Opens', echo:'Два голоса|Two Voices',
 lost:'Нулевой этаж|Floor Zero', shift:'Ночная смена|Night Shift', print:'До звонка|Before the Alarm'
}
export const endingLines = {
 sand:'В комнате больше некому проснуться.|Nobody is left to wake up.',
 untilted:'Внутри рубина всё ещё идёт снег.|It still snows inside the ruby.',
 dawn:'Впервые наступило утро.|Morning came at last.',
 echo:'В 06:42 я услышал их обоих.|At 06:42 I heard them both.',
 lost:'Лифт уехал. На коврике остались мокрые следы.|The lift left. Wet tracks remained on the mat.',
 shift:'На другом конце ответили моим голосом.|The voice on the line was mine.',
 print:'В 02:16 я разбудил себя. На пятом снимке уже утро.|At 02:16 I woke myself up. In the fifth print, it is morning.'
}
const row = (id, area, ch, pos, goal, action, to, text) => ({id,area,ch,pos,goal,action,links:typeof to==='string'?[[action,to]]:to,text})
export const epilogue = [
 row('phone','bedroom',6,null,'Телефон на зарядке|Phone charging','Проверить телефон|Check phone',[
  ['Отключить · 10 %|Unplug · 10%','sleep'],['Оставить до утра · 100 %|Charge overnight · 100%','sleepFire']
 ],'Лампа горит. Телефон лежит на тумбочке.|The lamp is on. Your phone is on the nightstand.'),
 row('sleep','bedroom',6,null,'Положи телефон на тумбу|Put the phone on the nightstand','Лечь спать|Go to sleep','morningAlarm'),
 row('sleepFire','bedroom',6,null,'Телефон под подушкой|Phone under the pillow','Лечь спать|Go to sleep','wake'),
 row('morningAlarm','home',6,[-4.57,.91,-1.24],'Выключи будильник|Silence the alarm','Выключить|Silence','morningLetter'),
 row('morningLetter','home',6,[1.19,.77,-1.7],'Найди письмо рядом с чашками|Find the letter by the cups','Осмотреть|Inspect',[
  ['Прочитать письмо|Read the letter','morningWindow'],['Настроить старый канал|Tune the old channel','memorySeal']
 ],'Тот же сигнал. На экране на мгновение появляется 0.1.9.|The same signal. For a moment, the screen shows 0.1.9.'),
 row('morningWindow','home',6,[2.97,1.55,-2.09],'Окно на кухне|Kitchen window','Окно|Window',[
  ['Посмотреть за окно|Look outside','paperFall'],['Сложить из письма лодочку|Fold the letter into a boat','boatDoor']
 ],'На обороте написано «Если за окном бумага, сложи из письма лодку».|On the back it says, “If the sky is paper, fold this letter into a boat.”'),
 row('paperFall','paper',6,null,'За окном был лист бумаги|There was only paper behind the window','Закрыть глаза|Close your eyes','@sand'),
 row('ashDrawer','ruins',6,[-4.57,.91,-1.24],'Выдвинь ящик у кровати|Open the bedside drawer','Ящик|Drawer','ashTV'),
 row('ashTV','ruins',6,[.49,1.01,1.61],'Смахни пепел с тумбы под ТВ|Brush the ash off the TV stand','Осмотреть|Inspect','ashShelf'),
 row('ashShelf','ruins',6,[2.03,1.95,-2.0],'Проверь полку над книгами|Check the shelf above the books','Взять тюленя|Take the seal','ruby'),
 row('ruby','ruby',6,null,'Лёд растаял. Сердце осталось горячим.|The ice melted. The heart stayed warm.','Продолжить|Continue','@untilted'),
 row('boatDoor','home',7,[3,1.1,6.96],'Отнеси лодочку к входной двери|Take the boat to the front door','Открыть|Open','shoreChoice'),
 row('shoreChoice','shore',7,null,'Лодочка у кромки льда|The boat at the edge of the ice','Решить|Choose',[
  ['Отпустить тюленя|Let the seal go','dawnScene'],['Ответить на сигнал|Answer the signal','relayLeft']
 ]),
 row('dawnScene','dawn',7,null,'Лодочка вернётся одна|The boat will return alone','Дождаться рассвета|Wait for dawn','@dawn'),
 row('relayLeft','crossing',7,null,'Первый буй|First buoy','Передать сигнал|Transmit','relayRight'),
 row('relayRight','crossing',7,null,'Второй буй|Second buoy','Передать сигнал|Transmit','relayCenter'),
 row('relayCenter','crossing',7,null,'Третий буй|Third buoy','Передать сигнал|Transmit','echoScene'),
 row('echoScene','echo',7,null,'Он звал маму|He was calling his mother','Досмотреть|Continue','@echo'),
 row('memorySeal','archive',8,[3.54,.4,-.64],'Подними тюленя у холодильника|Lift the seal by the refrigerator','Поднять|Lift','memoryKey'),
 row('memoryKey','archive',8,[3.75,.15,-.39],'Возьми ключ 217|Pick up key 217','Взять ключ|Take key','memoryDoor'),
 row('memoryDoor','archive',8,[3,1.1,6.96],'Выйди в подъезд|Enter the stairwell','Открыть|Open','stairs01'),
 row('stairs01','landing01',8,[-2.53,1,-1.70],'Поднимись по лестнице на этаж 02|Take the stairs to floor 02','На 02 этаж|To floor 02','mail02'),
 row('mail02','landing02',8,[2.05,1.26,-1.6],'Открой ящик 217 на этаже 02|Open mailbox 217 on floor 02','Взять письмо|Take the letter','stairs02','Код начинается с нуля. Дальше единица.|Start with zero. Then one.'),
 row('stairs02','landing02',8,[-2.53,1,-1.70],'Поднимись на этаж 07|Climb to floor 07','На 07 этаж|To floor 07','mail07'),
 row('mail07','landing07',8,[2.05,1.26,-1.6],'Открой ящик 217 на этаже 07|Open mailbox 217 on floor 07','Взять письмо|Take the letter','liftCall','Последняя цифра — девять.|Nine comes last.'),
 row('liftCall','landing07',8,[0,1.17,-1.97],'Вызови лифт|Call the lift','Вызвать|Call','liftCode'),
 row('liftCode','cabin',8,[.85,1.25,-1.15],'Введи код из писем|Enter the code from the two letters','Клавиатура|Keypad','liftZero'),
 row('liftZero','cabin',8,null,'Лифт. Нулевой этаж|Lift. Floor zero','Решить|Choose',[
  ['Дождаться конца поездки|Wait for the ride to end','@lost'],['Остаться на смену|Stay on shift','radioCheck']
 ],'Двери открылись. На коврике видны мокрые следы.|The doors opened. Wet tracks lead across the mat.'),
 row('radioCheck','dispatch',9,[-1.47,1.02,-1.33],'Проверь рацию слева|Check the radio on the left','Рация|Radio','logBook','Диспетчер, вы на нулевом этаже. Кто вы?|Dispatcher, you are on floor zero. Who are you?'),
 row('logBook','dispatch',9,[1.38,.96,-1.32],'Прочитай журнал справа|Read the logbook on the right','Журнал|Logbook',[
  ['Ответить по рации|Reply by radio','reply'],['Проявить плёнку|Develop the film','negative']
 ],'В журнале моя подпись. Дата завтрашняя. В конверте лежит пятый кадр.|My signature is in the log. The date is tomorrow. There is a fifth frame in the envelope.'),
 row('reply','dispatch',9,[-1.47,1.02,-1.33],'Вернись к рации|Return to the radio','Ответить|Reply','@shift'),
 row('negative','lab',10,[-1.69,1.22,-1.36],'Вставь плёнку в фотоувеличитель слева|Insert the film in the enlarger on the left','Вставить|Insert','focus'),
 row('focus','lab',10,[-1.69,1.22,-1.36],'Настрой резкость до четвёртой отметки|Focus on the fourth notch','Настроить|Focus','develop'),
 row('develop','lab',10,[1.61,.98,-1.32],'Прояви снимок в правом лотке|Develop the print in the right tray','Проявить|Develop','callHome'),
 row('callHome','lab',10,[0,1.02,-1.25],'Вызови квартиру 217|Call apartment 217','Позвонить|Call','fifthPhoto'),
 row('fifthPhoto','lab',10,null,'02:16. До звонка ещё минута.|02:16. One minute before the alarm.','Досмотреть|Continue','@print')
]
export const isFixed = area => ['yard','bedroom','paper','ruby','shore','dawn','echo','crossing'].includes(area)
export const indoorHome = area => ['home','fire','ruins','archive'].includes(area)
export const roomBounds = {
 landing01:[-3.24,3.24,-3.21,3.25], landing02:[-3.24,3.24,-3.21,3.25], landing07:[-3.24,3.24,-3.21,3.25],
 cabin:[-1.09,1.09,-1.40,1.55], dispatch:[-3.24,3.24,-3.21,3.25], lab:[-3.24,3.24,-3.21,3.25]
}
export const buoyLane = {relayLeft:-1, relayRight:1, relayCenter:0}
export const waitBefore = {sleepFire:1.2,paperFall:4.8, ruby:2, dawnScene:3, echoScene:3, liftZero:3, callHome:3.4, fifthPhoto:4}
