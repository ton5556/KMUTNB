import os
import face_recognition

def load_data(dataset_folder):
    """Load facial images and scores from the dataset folder."""
    known_face_encodings = []  # list ของ encoding ใบหน้าทั้งหมด
    known_face_names = []      # list ของชื่อบุคคล
    all_scores = {}            # dict ที่เก็บคะแนนของแต่ละบุคคล
# ตัวแปรสำหรับ widget(กำหนดเป็น Global เพื่อให้เข้าถึงได้ง่าย) ตัวแปรหรือค่าที่ถูกกำหนดไว้ภายนอกฟังก์ชันหรือคลาส และสามารถเข้าถึงหรือแก้ไขได้จากส่วนใดก็ได้ของโปรแกรมทั้งหมด

    if not os.path.isdir(dataset_folder):
        raise FileNotFoundError(f"Dataset folder '{dataset_folder}' not found.")

    for person_name in os.listdir(dataset_folder): #วนลูปชื่อไฟล์/โฟลเดอร์ทั้งหมดในโฟลเดอร์ dataset หลัก (แต่ละชื่อจะถูกเก็บในตัวแปร person_name)
        person_folder = os.path.join(dataset_folder, person_name)
# การนำชื่อโฟลเดอร์หลัก (dataset_folder) มาต่อกับชื่อโฟลเดอร์ย่อย (person_name) เพื่อสร้าง path เต็มไปยังโฟลเดอร์ของแต่ละบุคคล 
#ถ้า dataset_folder คือ "D:/KMUTNB/Com_pro/Project_1/Make_Face_ME/face_recognition_study/dataset"
# และ person_name คือ "John"
# ผลลัพธ์ที่ได้ใน person_folder จะเป็น"D:/KMUTNB/Com_pro/Project_1/Make_Face_ME/face_recognition_study/dataset/John"
 
        if not os.path.isdir(person_folder):
#ตรวจสอบว่า path ที่ได้ (person_folder) เป็นโฟลเดอร์หรือไม่(กันกรณีที่ใน dataset มีไฟล์อื่นที่ไม่ใช่โฟลเดอร์)
            continue #เพื่อข้ามรอบนี้ของลูปทันที

        image_file = None #กำหนดตัวแปรสำหรับเก็บ path ของไฟล์รูปภาพใบหน้า เริ่มต้นเป็น None
        score_file = None #กำหนดตัวแปรสำหรับเก็บ path ของไฟล์คะแนน เริ่มต้นเป็น None

        for f in os.listdir(person_folder):                   #วนลูปชื่อไฟล์ทั้งหมดในโฟลเดอร์ของแต่ละบุคคล (แต่ละชื่อจะถูกเก็บในตัวแปร f)
            if f.lower().endswith(('.jpg', '.jpeg', '.png')): #ตรวจสอบว่าไฟล์นั้นมีนามสกุลเป็น .jpg, .jpeg หรือ .png (รองรับทั้งตัวพิมพ์ใหญ่และพิมพ์เล็ก)
                image_file = os.path.join(person_folder, f)   #ถ้าใช่ จะสร้าง path เต็มไปยังไฟล์รูปภาพนั้นโดยการนำชื่อโฟลเดอร์ของบุคคลมาต่อกับชื่อไฟล์ แล้วเก็บไว้ในตัวแปร image_file
            elif f.lower().endswith('.txt'):                  #ตรวจสอบว่าไฟล์นั้นมีนามสกุลเป็น .txt (รองรับทั้งตัวพิมพ์ใหญ่และพิมพ์เล็ก)
                score_file = os.path.join(person_folder, f)   #ถ้าใช่ จะสร้าง path เต็มไปยังไฟล์คะแนนนั้นโดยการนำชื่อโฟลเดอร์ของบุคคลมาต่อกับชื่อไฟล์ แล้วเก็บไว้ในตัวแปร score_file

        if image_file and score_file:                         #ตรวจสอบว่าได้พบทั้งไฟล์รูปภาพและไฟล์คะแนน (ทั้งสองตัวแปรไม่เป็น None)
            try:                                              #เริ่มต้นบล็อก try เพื่อจับข้อผิดพลาดที่อาจเกิดขึ้นระหว่างการโหลดข้อมูล
                image = face_recognition.load_image_file(image_file) #โหลดภาพจากไฟล์ที่ระบุใน image_file โดยใช้ฟังก์ชัน load_image_file จากไลบรารี face_recognition
                face_encodings_list = face_recognition.face_encodings(image) #สร้าง Face Encoding จากภาพที่โหลดมา โดยใช้ฟังก์ชัน face_encodings ซึ่งจะคืนค่าเป็น list ของ encoding ใบหน้าที่พบในภาพนั้น

                if not face_encodings_list: #ถ้าไม่พบใบหน้าในภาพ (list ว่างเปล่า)
                    continue                #ข้ามรอบนี้ของลูปทันที

                face_encoding = face_encodings_list[0]  #ถ้าเจอใบหน้าอย่างน้อยหนึ่งใบในภาพ จะเลือกใช้ encoding ของใบหน้าแรก (index 0)

                with open(score_file, "r", encoding='utf-8') as f:                        #เปิดไฟล์คะแนนที่ระบุใน score_file ในโหมดอ่าน ("r") โดยใช้การเข้ารหัสแบบ UTF-8
                    scores = dict(line.strip().split('=') for line in f if '=' in line)   #อ่านแต่ละบรรทัดในไฟล์ และแปลงเป็น dictionary โดยแยก key กับ value ด้วยเครื่องหมาย '=' (จะข้ามบรรทัดที่ไม่มี '=')
                    scores = {k.strip(): float(v.strip()) for k, v in scores.items()}     #ลบช่องว่างรอบๆ key และ value แล้วแปลง value เป็น float

                known_face_encodings.append(face_encoding)       #เพิ่ม encoding ใบหน้าที่ได้ลงใน list ของ known_face_encodings
            #เมธอดของลิสต์ ที่ใช้สำหรับ เพิ่มองค์ประกอบเพียงหนึ่งเดียว ลงท้ายลิสต์ที่มีอยู่เดิม 
                known_face_names.append(person_name)             #เพิ่มชื่อบุคคล (ชื่อโฟลเดอร์) ลงใน list ของ known_face_names
                all_scores[person_name] = scores                 #เพิ่มคะแนนของบุคคลนั้นลงใน dictionary ของ all_scores โดยใช้ชื่อบุคคลเป็น key และ dictionary ของคะแนนเป็น value

            except Exception as e:          #จับข้อผิดพลาดที่อาจเกิดขึ้นระหว่างการโหลดข้อมูล
        #except จะเป็นส่วนที่ใช้ในการจัดการหรือตอบสนองต่อข้อผิดพลาดที่เกิดขึ้น
                
                print(f"Error loading {person_name}: {e}")       #แสดงข้อความข้อผิดพลาดพร้อมชื่อบุคคลที่เกิดปัญหา

    return known_face_encodings, known_face_names, all_scores    #คืนค่า list ของ known_face_encodings, known_face_names และ dictionary ของ all_scores

def main():
    dataset_folder = "D:/KMUTNB/Com_pro/Project_1/Make_Face_ME/face_recognition_study/dataset"
    
    # Load facial data and scores
    known_face_encodings, known_face_names, all_scores = load_data(dataset_folder)

    # Print loaded data
    print("Loaded face encodings for the following individuals:")

    for name in known_face_names:                              #วนลูปชื่อบุคคลแต่ละคน
        print(f"- {name}")                                     #แสดงชื่อบุคคล
        # แสดงผลคะแนนของแต่ละบุคคล
        if name in all_scores:                                 #ตรวจสอบว่ามีคะแนนของบุคคลนี้หรือไม่
            print("  Scores:")                                 #แสดงข้อความ Scores:
            for subject, score in all_scores[name].items():    #วนลูปวิชา/หัวข้อและคะแนนของบุคคลนั้น
                print(f"    {subject}: {score}")               #แสดงชื่อวิชา/หัวข้อและคะแนน
        else:
            print("  No scores found.")                        #ถ้าไม่มีคะแนนจะแสดงข้อความว่าไม่พบคะแนน

    # add additional functionality 

if __name__ == "__main__": #global variable 
    main()
