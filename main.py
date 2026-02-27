from PyQt5 import QtWidgets, QtGui, uic
from PyQt5.QtWidgets import QFileDialog, QMessageBox
from PyQt5.QtGui import QPixmap
import sys
import cv2
import numpy as np
import matplotlib.pyplot as plt


qtcreator_file = "DESIGN.ui"
Ui_MainWindow, QtBaseClass = uic.loadUiType(qtcreator_file)


class DesignWindow(QtWidgets.QMainWindow, Ui_MainWindow):

    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.image = None
        self.gray_image = None

        # Connexions boutons
        self.Browse.clicked.connect(self.get_image)
        self.DisplayRedChan.clicked.connect(self.showRedChannel)
        self.DisplayGreenChan.clicked.connect(self.showGreenChannel)
        self.DisplayBlueChan.clicked.connect(self.showBlueChannel)
        self.DisplayColorHist.clicked.connect(self.show_HistColor)
        self.DisplayGrayImg.clicked.connect(self.show_UpdatedImgGray)
        self.DisplayGrayHist.clicked.connect(self.show_HistGray)

    # ------------------------------------------------
    # Conversion OpenCV → QPixmap (robuste)
    # ------------------------------------------------
    def convert_cv_qt(self, cv_image):
        if len(cv_image.shape) == 2:  # Gray
            h, w = cv_image.shape
            qt_img = QtGui.QImage(
                cv_image.data, w, h, w,
                QtGui.QImage.Format_Grayscale8
            )
        else:  # BGR
            h, w, ch = cv_image.shape
            bytes_per_line = ch * w
            qt_img = QtGui.QImage(
                cv_image.data, w, h,
                bytes_per_line,
                QtGui.QImage.Format_BGR888
            )

        return QPixmap.fromImage(qt_img)

    # ------------------------------------------------
    # Charger image
    # ------------------------------------------------
    def get_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if not file_path:
            return

        self.image = cv2.imread(file_path)

        if self.image is None:
            QMessageBox.critical(
                self,
                "Erreur",
                "Impossible de charger l'image."
            )
            return

        pixmap = self.convert_cv_qt(self.image)
        self.OriginalImg.setPixmap(pixmap)
        self.OriginalImg.setScaledContents(True)

        self.showDimensions()

    # ------------------------------------------------
    # Dimensions
    # ------------------------------------------------
    def showDimensions(self):
        h, w, ch = self.image.shape
        self.Dimensions.setText(
            f"Hauteur : {h}\nLargeur : {w}\nCanaux : {ch}"
        )

    # ------------------------------------------------
    # Canaux RGB
    # ------------------------------------------------
    def showRedChannel(self):
        if self.image is None:
            return

        b, g, r = cv2.split(self.image)
        red_img = cv2.merge([np.zeros_like(b),
                             np.zeros_like(g),
                             r])

        pixmap = self.convert_cv_qt(red_img)
        self.RedChannel.setPixmap(pixmap)
        self.RedChannel.setScaledContents(True)

    def showGreenChannel(self):
        if self.image is None:
            return

        b, g, r = cv2.split(self.image)
        green_img = cv2.merge([np.zeros_like(b),
                               g,
                               np.zeros_like(r)])

        pixmap = self.convert_cv_qt(green_img)
        self.GreenChannel.setPixmap(pixmap)
        self.GreenChannel.setScaledContents(True)

    def showBlueChannel(self):
        if self.image is None:
            return

        b, g, r = cv2.split(self.image)
        blue_img = cv2.merge([b,
                              np.zeros_like(g),
                              np.zeros_like(r)])

        pixmap = self.convert_cv_qt(blue_img)
        self.BlueChannel.setPixmap(pixmap)
        self.BlueChannel.setScaledContents(True)

    # ------------------------------------------------
    # Histogramme Couleur
    # ------------------------------------------------
    def show_HistColor(self):
        if self.image is None:
            return

        colors = ('b', 'g', 'r')
        plt.figure()

        for i, col in enumerate(colors):
            hist = cv2.calcHist([self.image], [i],
                                None, [256], [0, 256])
            plt.plot(hist, color=col)

        plt.title("Histogramme Couleur")
        plt.xlabel("Intensité")
        plt.ylabel("Pixels")

        plt.savefig("Color_Histogram.png")
        plt.close()

        pixmap = QPixmap("Color_Histogram.png")
        self.ColorHist.setPixmap(pixmap)
        self.ColorHist.setScaledContents(True)

    # ------------------------------------------------
    # Lire contraste
    # ------------------------------------------------
    def getContrast(self):
        try:
            return float(self.Contrast.text())
        except:
            return 1.0

    # ------------------------------------------------
    # Lire brillance
    # ------------------------------------------------
    def getBrightness(self):
        try:
            return float(self.Brightness.text())
        except:
            return 0

    def show_UpdatedImgGray(self):
        if self.image is None:
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)

        try:
            alpha = float(self.Contrast.text())
        except:
            alpha = 1.0

        try:
            beta = float(self.Brightness.text())
        except:
            beta = 0

        updated = cv2.convertScaleAbs(gray,
                                      alpha=alpha,
                                      beta=beta)

        self.gray_image = updated

        pixmap = self.convert_cv_qt(updated)
        self.GrayImg.setPixmap(pixmap)
        self.GrayImg.setScaledContents(True)

    # ------------------------------------------------
    # Histogramme Gray
    # ------------------------------------------------
    def show_HistGray(self):
        if self.gray_image is None:
            return

        plt.figure()

        hist = cv2.calcHist([self.gray_image],
                            [0], None,
                            [256], [0, 256])
        plt.plot(hist, color='black')

        plt.title("Histogramme Gray")
        plt.xlabel("Intensité")
        plt.ylabel("Pixels")

        plt.savefig("Gray_Histogram.png")
        plt.close()

        pixmap = QPixmap("Gray_Histogram.png")
        self.GrayHist.setPixmap(pixmap)
        self.GrayHist.setScaledContents(True)


# ------------------------------------------------
# MAIN
# ------------------------------------------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DesignWindow()
    window.show()
    sys.exit(app.exec_())
