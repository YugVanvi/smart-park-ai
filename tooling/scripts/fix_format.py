import os
from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE

def fix_formatting():
    prs = Presentation('SmartParkingPredictor.pptx')
    
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text_frame"):
                tf = shape.text_frame
                tf.word_wrap = True
                tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
                
            if hasattr(shape, "table"):
                for row in shape.table.rows:
                    for cell in row.cells:
                        if hasattr(cell, "text_frame"):
                            cell.text_frame.word_wrap = True

    prs.save('SmartParkingPredictor.pptx')
    print("Format issues fixed: applied auto-fit and word wrap globally.")

if __name__ == '__main__':
    fix_formatting()
