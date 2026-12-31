import {epilogue} from './branches.js'
// Each row describes a saved checkpoint, its physical location and the nearby interaction.
export const chapters=['Две семнадцать|Two seventeen','Следы на стекле|Marks on the glass','Белая тишина|White silence','Ледяной круг|The ice circle','Ещё одна минута|One more minute','На траве|In the grass','Вторая ночь|Second Night','Обратный сигнал|Return Signal','Потерянные воспоминания|Lost Memories','Ночная смена|Night Shift','Пятый снимок|The Fifth Print']
export const stages=[
 ['clock',0,[-4.57,.91,-1.24],'Отключи будильник|Silence the alarm','Выключить|Silence'],
 ['door',0,[-3,1,0],'Открой дверь спальни|Open the bedroom door','Открыть|Open'],
 ['letter',0,[1.19,.77,-1.7],'Забери письмо у чашек|Take the letter by the cups','Читать|Read','note'],
 ['radio',0,[.49,1.26,1.61],'Настрой телевизионный приёмник|Tune the television receiver','Настроить|Tune','radio'],
 ['window',0,[2.97,1.55,-2.09],'Посмотри в окно кухни|Look through the kitchen window','Посмотреть|Look'],
 ['pup',0,[3.54,.4,-.64],'Найди тюленя на кухне|Find the seal in the kitchen','Взять|Pick up'],
 ['bath',1,[6,.62,4.78],'Отнеси тюленя в ванную|Take the seal to the bathroom','Положить в ванну|Set in bath'],
 ['valve',1,[6,.62,4.78],'Настрой три вентиля|Balance three valves','Открыть вентили|Turn valves','valves'],
 ['mist',1,[4.99,1.54,3.84],'Осмотри зеркало, пока набирается вода|Inspect the mirror as the bath fills','Осмотреть зеркало|Inspect mirror','mirror'],
 ['pet',1,[6,.62,4.78],'Погладь тюленя|Pet the seal','Погладить|Pet'],
 ['tag',1,[6,.62,4.78],'Забери тюленя с собой|Take the seal with you','Взять|Pick up'],
 ['chain',1,[3,1.33,6.96],'Сними цепочку с входной двери|Release the front door chain','Открыть замок|Unlock','chain'],
 ['portal',1,[6,.62,4.78],'Вернись к водовороту в ванне|Return to the whirlpool in the tub','Войти|Enter'],
 ['land',2,[0,.42,4.65],'Отпусти тюленя в море|Release the seal into the sea','Отпустить|Set down'],
 ['trail',2,[0,.36,2.9],'Иди за тюленем к трещине|Follow the seal to the crack','Осмотреть лёд|Inspect ice'],
 ['route',2,[.91,.27,2.63],'Проложи путь по льду|Chart a path over the ice','Выбрать путь|Trace path','grid'],
 ['circle',3,[0,.14,-11.93],'Позови тюленей у кромки|Call the seals at the edge','Круг тюленей|Seal circle','witnesses'],
 ['wake',4,[-3,1,0],'Открой дверь спальни|Open the bedroom door','Открыть|Open'],
 ['escape',4,[3,1.1,6.96],'Доберись до входной двери|Get to the front door','Выйти|Leave'],
 ['stars',5,null,'Смотри, как сходятся звёзды|Watch the stars gather','Закрыть глаза|Close your eyes']
].map(([id,ch,pos,goal,action,task])=>({id,ch,pos,goal,action,task,area:ch<2?'home':ch<4?'ice':ch===4?'fire':'yard'}))
stages.push(...epilogue)
export const originalNote=['Письмо|Letter','За окнами ничего не осталось.|Behind the windows there is nothing left.']

