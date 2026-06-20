from datetime import datetime, timezone
import time
import json
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QSpinBox,
    QDoubleSpinBox,
    QGroupBox,
    QScrollArea,
    QDateEdit,
    QTextEdit,
    QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QDate
from app.core.logger import logger
from app.services.settings_service import settings_service
from app.api.fbr_client import fbr_client
from app.db.session import SessionLocal
from app.db.models import ScenarioTestRecord, ScenarioTestItem


class ScenarioTestWorker(QThread):
    finished = pyqtSignal(dict, dict)
    log = pyqtSignal(str)

    def __init__(self, invoice_data, motorcycle_model):
        super().__init__()
        self.invoice_data = invoice_data
        self.motorcycle_model = motorcycle_model
        self.start_time = None

    def run(self):
        self.start_time = time.time()
        try:
            self.log.emit("Preparing invoice data...")
            self.log.emit("Sending to FBR API...")
            result_data = fbr_client.post_invoice(self.invoice_data)
            result = {"status_code": 200, "response": result_data}
            self.log.emit(f"Received response with status code: {result.get('status_code')}")
            self.finished.emit(result, self.invoice_data)
        except Exception as e:
            error_msg = str(e)
            status_code = 500
            if " - " in error_msg:
                parts = error_msg.split(" - ")
                if len(parts) > 1 and parts[0].startswith("IRIS Error: "):
                    try:
                        status_code = int(parts[0].replace("IRIS Error: ", ""))
                    except ValueError:
                        pass
            self.log.emit(f"Error: {error_msg}")
            result = {"status_code": status_code, "response": {"error": error_msg}}
            self.finished.emit(result, self.invoice_data)
            logger.error(f"Scenario test failed: {e}", exc_info=True)


class ScenarioTestingPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Scenario Testing")
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        title_label = QLabel("FBR Scenario Testing")
        title_label.setObjectName("pageHeader")
        main_layout.addWidget(title_label)

        top_buttons = QHBoxLayout()
        top_buttons.addStretch(1)
        self.prefill_btn = QPushButton("Pre-fill Sample Data")
        self.prefill_btn.setObjectName("primaryButton")
        self.prefill_btn.clicked.connect(self._prefill_sample_data)
        top_buttons.addWidget(self.prefill_btn)
        main_layout.addLayout(top_buttons)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(15)
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        # Invoice Details Group
        invoice_group = QGroupBox("Invoice Details")
        invoice_layout = QGridLayout(invoice_group)
        invoice_layout.setSpacing(10)

        self.invoice_type = QLineEdit("Sale Invoice")
        invoice_layout.addWidget(QLabel("Invoice Type:"), 0, 0)
        invoice_layout.addWidget(self.invoice_type, 0, 1)

        self.invoice_date = QDateEdit()
        self.invoice_date.setCalendarPopup(True)
        self.invoice_date.setDate(QDate.currentDate())
        invoice_layout.addWidget(QLabel("Invoice Date:"), 0, 2)
        invoice_layout.addWidget(self.invoice_date, 0, 3)

        self.invoice_ref_no = QLineEdit("0")
        invoice_layout.addWidget(QLabel("Invoice Ref No:"), 1, 0)
        invoice_layout.addWidget(self.invoice_ref_no, 1, 1)

        self.scenario_combo = QComboBox()
        self.scenario_combo.addItems([
            "SN001 - Standard Sale",
            "SN002 - Discount",
            "SN003 - Tax Exempt",
            "SN008 - Sale of 3rd Schedule Goods",
            "SN020 - Sale of Electric Vehicles",
            "SN026 - Sale to End Consumer by Retailers",
            "SN027 - Sale to End Consumer by Retailers",
            "SN028 - Sale to End Consumer by Retailers"
        ])
        invoice_layout.addWidget(QLabel("Scenario ID:"), 1, 2)
        invoice_layout.addWidget(self.scenario_combo, 1, 3)

        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "Select Model",
            "CD 70",
            "CG 125",
            "Pridor",
            "CG 125S",
            "CB 125F",
            "CG 150",
            "CB 150F",
            "EV"
        ])
        self.model_combo.currentIndexChanged.connect(self._on_model_changed)
        invoice_layout.addWidget(QLabel("Motorcycle Model:"), 2, 0, 1, 2)
        invoice_layout.addWidget(self.model_combo, 2, 2, 1, 2)

        scroll_layout.addWidget(invoice_group)

        # Seller Information Group
        seller_group = QGroupBox("Seller Information")
        seller_layout = QGridLayout(seller_group)
        seller_layout.setSpacing(10)

        self.seller_ntn_cnic = QLineEdit()
        seller_layout.addWidget(QLabel("Seller NTN/CNIC:"), 0, 0)
        seller_layout.addWidget(self.seller_ntn_cnic, 0, 1)

        self.seller_business_name = QLineEdit()
        seller_layout.addWidget(QLabel("Seller Business Name:"), 0, 2)
        seller_layout.addWidget(self.seller_business_name, 0, 3)

        self.seller_province = QComboBox()
        self.seller_province.addItems([
            "", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
            "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir"
        ])
        seller_layout.addWidget(QLabel("Seller Province:"), 1, 0)
        seller_layout.addWidget(self.seller_province, 1, 1)

        self.seller_address = QLineEdit()
        seller_layout.addWidget(QLabel("Seller Address:"), 1, 2)
        seller_layout.addWidget(self.seller_address, 1, 3)

        scroll_layout.addWidget(seller_group)

        # Buyer Information Group
        buyer_group = QGroupBox("Buyer Information")
        buyer_layout = QGridLayout(buyer_group)
        buyer_layout.setSpacing(10)

        self.buyer_ntn_cnic = QLineEdit("3710505701479")
        buyer_layout.addWidget(QLabel("Buyer NTN/CNIC:"), 0, 0)
        buyer_layout.addWidget(self.buyer_ntn_cnic, 0, 1)

        self.buyer_business_name = QLineEdit("FERTILIZER MANUFAC IRS NEW")
        buyer_layout.addWidget(QLabel("Buyer Business Name:"), 0, 2)
        buyer_layout.addWidget(self.buyer_business_name, 0, 3)

        self.buyer_province = QComboBox()
        self.buyer_province.addItems([
            "", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
            "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir"
        ])
        self.buyer_province.setCurrentText("Sindh")
        buyer_layout.addWidget(QLabel("Buyer Province:"), 1, 0)
        buyer_layout.addWidget(self.buyer_province, 1, 1)

        self.buyer_address = QLineEdit("Karachi")
        buyer_layout.addWidget(QLabel("Buyer Address:"), 1, 2)
        buyer_layout.addWidget(self.buyer_address, 1, 3)

        self.buyer_registration_type = QComboBox()
        self.buyer_registration_type.addItems(["Registered", "Unregistered"])
        self.buyer_registration_type.setCurrentText("Unregistered")
        buyer_layout.addWidget(QLabel("Buyer Registration Type:"), 2, 0)
        buyer_layout.addWidget(self.buyer_registration_type, 2, 1)

        scroll_layout.addWidget(buyer_group)

        # Items Group
        items_group = QGroupBox("Items")
        items_layout = QVBoxLayout(items_group)

        self.items_table = QTableWidget()
        self.items_table.setColumnCount(17)
        self.items_table.setHorizontalHeaderLabels([
            "HS Code", "Product Description", "Rate", "UoM", "Quantity",
            "Total Values", "Value Sales Excl ST", "Fixed Notified Value",
            "Sales Tax Applicable", "ST Withheld", "Extra Tax", "Further Tax",
            "SRO Schedule No", "FED Payable", "Discount", "Sale Type", "SRO Item Serial No"
        ])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.items_table.setRowCount(1)
        self._init_item_row(0)
        items_layout.addWidget(self.items_table)

        items_buttons = QHBoxLayout()
        items_buttons.addStretch(1)
        self.add_item_btn = QPushButton("Add Item")
        self.add_item_btn.setObjectName("primaryButton")
        self.add_item_btn.clicked.connect(self._add_item_row)
        items_buttons.addWidget(self.add_item_btn)
        self.remove_item_btn = QPushButton("Remove Selected Item")
        self.remove_item_btn.setObjectName("resetButton")
        self.remove_item_btn.clicked.connect(self._remove_item_row)
        items_buttons.addWidget(self.remove_item_btn)
        items_layout.addLayout(items_buttons)
        scroll_layout.addWidget(items_group)

        # JSON Output Group
        json_group = QGroupBox("Generated Invoice JSON")
        json_layout = QVBoxLayout(json_group)
        self.json_output = QTextEdit()
        self.json_output.setReadOnly(True)
        json_layout.addWidget(self.json_output)

        json_buttons = QHBoxLayout()
        json_buttons.addStretch(1)
        self.generate_json_btn = QPushButton("Generate Invoice JSON")
        self.generate_json_btn.setObjectName("primaryButton")
        self.generate_json_btn.clicked.connect(self._generate_json)
        json_buttons.addWidget(self.generate_json_btn)
        json_layout.addLayout(json_buttons)
        scroll_layout.addWidget(json_group)

        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch(1)
        self.reset_btn = QPushButton("Reset Form")
        self.reset_btn.setObjectName("resetButton")
        self.reset_btn.clicked.connect(self._reset_form)
        buttons_layout.addWidget(self.reset_btn)
        self.test_btn = QPushButton("Test Scenario")
        self.test_btn.setObjectName("primaryButton")
        self.test_btn.clicked.connect(self._run_test)
        buttons_layout.addWidget(self.test_btn)
        scroll_layout.addLayout(buttons_layout)

        # Log
        log_group = QGroupBox("Test Log")
        log_layout = QVBoxLayout(log_group)
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(3)
        self.log_table.setHorizontalHeaderLabels(["Time", "Type", "Message"])
        self.log_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.log_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.log_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        log_layout.addWidget(self.log_table)
        scroll_layout.addWidget(log_group)

        self._load_settings()

    def _init_item_row(self, row):
        # HS Code
        self.items_table.setCellWidget(row, 0, QLineEdit("0101.2100"))
        # Product Description
        self.items_table.setCellWidget(row, 1, QLineEdit("test"))
        # Rate
        rate_combo = QComboBox()
        rate_combo.addItems(["18%", "17%", "16%", "0%"])
        self.items_table.setCellWidget(row, 2, rate_combo)
        # UoM
        uom_combo = QComboBox()
        uom_combo.addItems(["Numbers, pieces, units", "Kilograms", "Liters", "Meters", "Square meters"])
        self.items_table.setCellWidget(row, 3, uom_combo)
        # Quantity
        quantity_spin = QSpinBox()
        quantity_spin.setRange(0, 99999999)
        quantity_spin.setValue(100)
        self.items_table.setCellWidget(row, 4, quantity_spin)
        # Total Values
        total_values_spin = QDoubleSpinBox()
        total_values_spin.setRange(0, 99999999.99)
        total_values_spin.setValue(145)
        self.items_table.setCellWidget(row, 5, total_values_spin)
        # Value Sales Excl ST
        value_sales_spin = QDoubleSpinBox()
        value_sales_spin.setRange(0, 99999999.99)
        value_sales_spin.setValue(0)
        self.items_table.setCellWidget(row, 6, value_sales_spin)
        # Fixed Notified Value
        fixed_value_spin = QDoubleSpinBox()
        fixed_value_spin.setRange(0, 99999999.99)
        fixed_value_spin.setValue(1000)
        self.items_table.setCellWidget(row, 7, fixed_value_spin)
        # Sales Tax Applicable
        sales_tax_spin = QDoubleSpinBox()
        sales_tax_spin.setRange(0, 99999999.99)
        sales_tax_spin.setValue(180)
        self.items_table.setCellWidget(row, 8, sales_tax_spin)
        # ST Withheld
        st_withheld_spin = QDoubleSpinBox()
        st_withheld_spin.setRange(0, 99999999.99)
        st_withheld_spin.setValue(0)
        self.items_table.setCellWidget(row, 9, st_withheld_spin)
        # Extra Tax
        extra_tax_spin = QDoubleSpinBox()
        extra_tax_spin.setRange(0, 99999999.99)
        extra_tax_spin.setValue(0)
        self.items_table.setCellWidget(row, 10, extra_tax_spin)
        # Further Tax
        further_tax_spin = QDoubleSpinBox()
        further_tax_spin.setRange(0, 99999999.99)
        further_tax_spin.setValue(0)
        self.items_table.setCellWidget(row, 11, further_tax_spin)
        # SRO Schedule No
        self.items_table.setCellWidget(row, 12, QLineEdit(""))
        # FED Payable
        fed_payable_spin = QDoubleSpinBox()
        fed_payable_spin.setRange(0, 99999999.99)
        fed_payable_spin.setValue(0)
        self.items_table.setCellWidget(row, 13, fed_payable_spin)
        # Discount
        discount_spin = QDoubleSpinBox()
        discount_spin.setRange(0, 99999999.99)
        discount_spin.setValue(0)
        self.items_table.setCellWidget(row, 14, discount_spin)
        # Sale Type
        sale_type_combo = QComboBox()
        sale_type_combo.addItems([
            "Local", "3rd Schedule Goods", "Export", "Zero Rated", "Exempt"
        ])
        sale_type_combo.setCurrentText("3rd Schedule Goods")
        self.items_table.setCellWidget(row, 15, sale_type_combo)
        # SRO Item Serial No
        self.items_table.setCellWidget(row, 16, QLineEdit(""))

    def _add_item_row(self):
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        self._init_item_row(row)

    def _remove_item_row(self):
        current_row = self.items_table.currentRow()
        if current_row >= 0 and self.items_table.rowCount() > 1:
            self.items_table.removeRow(current_row)

    def _load_settings(self):
        active_settings = settings_service.get_active_settings()
        self.seller_ntn_cnic.setText(active_settings.get("seller_cnic") or active_settings.get("seller_ntn") or "")
        self.seller_business_name.setText(active_settings.get("business_name") or "")
        self.seller_province.setCurrentText(active_settings.get("seller_province") or "")
        self.seller_address.setText(active_settings.get("seller_address") or "")

    def _prefill_sample_data(self):
        # Invoice details
        self.invoice_type.setText("Sale Invoice")
        self.invoice_date.setDate(QDate(2025, 4, 21))
        self.invoice_ref_no.setText("0")
        self.scenario_combo.setCurrentText("SN008 - Sale of 3rd Schedule Goods")

        # Seller details
        active_settings = settings_service.get_active_settings()
        self.seller_ntn_cnic.setText("8885801")
        self.seller_business_name.setText(active_settings.get("business_name") or "Company 7")
        self.seller_province.setCurrentText("Sindh")
        self.seller_address.setText("Karachi")

        # Buyer details
        self.buyer_ntn_cnic.setText("3710505701479")
        self.buyer_business_name.setText("FERTILIZER MANUFAC IRS NEW")
        self.buyer_province.setCurrentText("Sindh")
        self.buyer_address.setText("Karachi")
        self.buyer_registration_type.setCurrentText("Unregistered")

        # Items table
        self.items_table.setRowCount(1)
        hs_code = self.items_table.cellWidget(0, 0)
        if hs_code: hs_code.setText("0101.2100")
        product_desc = self.items_table.cellWidget(0, 1)
        if product_desc: product_desc.setText("test")
        rate_combo = self.items_table.cellWidget(0, 2)
        if rate_combo: rate_combo.setCurrentText("18%")
        uom_combo = self.items_table.cellWidget(0, 3)
        if uom_combo: uom_combo.setCurrentText("Numbers, pieces, units")
        quantity_spin = self.items_table.cellWidget(0, 4)
        if quantity_spin: quantity_spin.setValue(100)
        total_values_spin = self.items_table.cellWidget(0, 5)
        if total_values_spin: total_values_spin.setValue(145)
        value_sales_spin = self.items_table.cellWidget(0, 6)
        if value_sales_spin: value_sales_spin.setValue(0)
        fixed_value_spin = self.items_table.cellWidget(0, 7)
        if fixed_value_spin: fixed_value_spin.setValue(1000)
        sales_tax_spin = self.items_table.cellWidget(0, 8)
        if sales_tax_spin: sales_tax_spin.setValue(180)
        st_withheld_spin = self.items_table.cellWidget(0, 9)
        if st_withheld_spin: st_withheld_spin.setValue(0)
        extra_tax_spin = self.items_table.cellWidget(0, 10)
        if extra_tax_spin: extra_tax_spin.setValue(0)
        further_tax_spin = self.items_table.cellWidget(0, 11)
        if further_tax_spin: further_tax_spin.setValue(0)
        sro_schedule = self.items_table.cellWidget(0, 12)
        if sro_schedule: sro_schedule.setText("")
        fed_payable_spin = self.items_table.cellWidget(0, 13)
        if fed_payable_spin: fed_payable_spin.setValue(0)
        discount_spin = self.items_table.cellWidget(0, 14)
        if discount_spin: discount_spin.setValue(0)
        sale_type_combo = self.items_table.cellWidget(0, 15)
        if sale_type_combo: sale_type_combo.setCurrentText("3rd Schedule Goods")
        sro_item_serial = self.items_table.cellWidget(0, 16)
        if sro_item_serial: sro_item_serial.setText("")

        self._add_log_entry("INFO", "Sample data pre-filled!")

    def _on_model_changed(self, index):
        model = self.model_combo.currentText()
        
        model_details = {
            "CD 70": {"item_name": "Honda CD 70", "sale_value": 90000.0, "pct_code": "8711.2010"},
            "CG 125": {"item_name": "Honda CG 125", "sale_value": 150000.0, "pct_code": "8711.2010"},
            "Pridor": {"item_name": "Honda Pridor", "sale_value": 110000.0, "pct_code": "8711.2010"},
            "CG 125S": {"item_name": "Honda CG 125S", "sale_value": 160000.0, "pct_code": "8711.2010"},
            "CB 125F": {"item_name": "Honda CB 125F", "sale_value": 190000.0, "pct_code": "8711.2010"},
            "CG 150": {"item_name": "Honda CG 150", "sale_value": 220000.0, "pct_code": "8711.2010"},
            "CB 150F": {"item_name": "Honda CB 150F", "sale_value": 260000.0, "pct_code": "8711.2010"},
            "EV": {"item_name": "Honda EV", "sale_value": 400000.0, "pct_code": "8711.2010"},
        }
        
        if model in model_details:
            details = model_details[model]
            if self.items_table.rowCount() > 0:
                product_desc = self.items_table.cellWidget(0, 1)
                if product_desc:
                    product_desc.setText(details["item_name"])
                fixed_value_spin = self.items_table.cellWidget(0, 7)
                if fixed_value_spin:
                    fixed_value_spin.setValue(details["sale_value"])
            if model == "EV":
                self.scenario_combo.setCurrentText("SN020 - Sale of Electric Vehicles")
                sale_type_combo = self.items_table.cellWidget(0, 15)
                if sale_type_combo:
                    sale_type_combo.setCurrentText("Local")
            else:
                self.scenario_combo.setCurrentText("SN001 - Standard Sale")

    def _reset_form(self):
        self.invoice_type.setText("Sale Invoice")
        self.invoice_date.setDate(QDate.currentDate())
        self.invoice_ref_no.setText("0")
        self.scenario_combo.setCurrentIndex(0)
        self.model_combo.setCurrentIndex(0)
        self.buyer_ntn_cnic.setText("")
        self.buyer_business_name.setText("")
        self.buyer_province.setCurrentIndex(0)
        self.buyer_address.setText("")
        self.buyer_registration_type.setCurrentIndex(0)
        self.items_table.setRowCount(1)
        self._init_item_row(0)
        self.json_output.clear()
        self._load_settings()
        self._add_log_entry("INFO", "Form reset!")

    def _add_log_entry(self, msg_type, message):
        row = self.log_table.rowCount()
        self.log_table.insertRow(row)
        time_item = QTableWidgetItem(datetime.now().strftime("%H:%M:%S"))
        type_item = QTableWidgetItem(msg_type)
        type_item.setForeground(Qt.GlobalColor.blue if msg_type == "INFO" else Qt.GlobalColor.red)
        message_item = QTableWidgetItem(message)
        self.log_table.setItem(row, 0, time_item)
        self.log_table.setItem(row, 1, type_item)
        self.log_table.setItem(row, 2, message_item)
        self.log_table.scrollToBottom()

    def _generate_json(self):
        # Collect items
        items = []
        for row in range(self.items_table.rowCount()):
            hs_code_widget = self.items_table.cellWidget(row, 0)
            product_desc_widget = self.items_table.cellWidget(row, 1)
            rate_widget = self.items_table.cellWidget(row, 2)
            uom_widget = self.items_table.cellWidget(row, 3)
            quantity_widget = self.items_table.cellWidget(row, 4)
            total_values_widget = self.items_table.cellWidget(row, 5)
            value_sales_widget = self.items_table.cellWidget(row, 6)
            fixed_value_widget = self.items_table.cellWidget(row, 7)
            sales_tax_widget = self.items_table.cellWidget(row, 8)
            st_withheld_widget = self.items_table.cellWidget(row, 9)
            extra_tax_widget = self.items_table.cellWidget(row, 10)
            further_tax_widget = self.items_table.cellWidget(row, 11)
            sro_schedule_widget = self.items_table.cellWidget(row, 12)
            fed_payable_widget = self.items_table.cellWidget(row, 13)
            discount_widget = self.items_table.cellWidget(row, 14)
            sale_type_widget = self.items_table.cellWidget(row, 15)
            sro_item_serial_widget = self.items_table.cellWidget(row, 16)

            item = {
                "hsCode": hs_code_widget.text() if hs_code_widget else "",
                "productDescription": product_desc_widget.text() if product_desc_widget else "",
                "rate": rate_widget.currentText() if rate_widget else "18%",
                "uoM": uom_widget.currentText() if uom_widget else "Numbers, pieces, units",
                "quantity": quantity_widget.value() if quantity_widget else 0,
                "totalValues": total_values_widget.value() if total_values_widget else 0.0,
                "valueSalesExcludingST": value_sales_widget.value() if value_sales_widget else 0.0,
                "fixedNotifiedValueOrRetailPrice": fixed_value_widget.value() if fixed_value_widget else 0.0,
                "salesTaxApplicable": sales_tax_widget.value() if sales_tax_widget else 0.0,
                "salesTaxWithheldAtSource": st_withheld_widget.value() if st_withheld_widget else 0.0,
                "extraTax": extra_tax_widget.value() if extra_tax_widget else 0.0,
                "furtherTax": further_tax_widget.value() if further_tax_widget else 0.0,
                "sroScheduleNo": sro_schedule_widget.text() if sro_schedule_widget else "",
                "fedPayable": fed_payable_widget.value() if fed_payable_widget else 0.0,
                "discount": discount_widget.value() if discount_widget else 0.0,
                "saleType": sale_type_widget.currentText() if sale_type_widget else "Local",
                "sroItemSerialNo": sro_item_serial_widget.text() if sro_item_serial_widget else ""
            }
            items.append(item)

        # Collect header data
        invoice_json = {
            "invoiceType": self.invoice_type.text(),
            "invoiceDate": self.invoice_date.date().toString("yyyy-MM-dd"),
            "sellerNTNCNIC": self.seller_ntn_cnic.text(),
            "sellerBusinessName": self.seller_business_name.text(),
            "sellerProvince": self.seller_province.currentText(),
            "buyerNTNCNIC": self.buyer_ntn_cnic.text(),
            "buyerBusinessName": self.buyer_business_name.text(),
            "buyerProvince": self.buyer_province.currentText(),
            "buyerAddress": self.buyer_address.text(),
            "sellerAddress": self.seller_address.text(),
            "invoiceRefNo": self.invoice_ref_no.text(),
            "scenarioId": self.scenario_combo.currentText().split(" - ")[0],
            "buyerRegistrationType": self.buyer_registration_type.currentText(),
            "items": items
        }

        # Output JSON
        self.json_output.setPlainText(json.dumps(invoice_json, indent=4, default=str))
        self._add_log_entry("INFO", "Invoice JSON generated!")

    def _save_test_result(self, result, invoice_data, motorcycle_model):
        """Saves test result to scenario test tables with strict data isolation."""
        try:
            db = SessionLocal()
            start_time = getattr(self.worker, 'start_time', time.time())
            execution_time_ms = int((time.time() - start_time) * 1000)
            active_settings = settings_service.get_active_settings()

            # Create test record
            test_record = ScenarioTestRecord(
                test_reference_number=invoice_data.get("invoice_number"),
                scenario_id=invoice_data.get("scenario_id"),
                scenario_description=self.scenario_combo.currentText(),
                status="SUCCESS" if 200 <= result.get("status_code", 0) < 300 else "FAILED",
                execution_time_ms=execution_time_ms,
                motorcycle_model=motorcycle_model,
                buyer_name=invoice_data.get("buyer_business_name"),
                buyer_cnic=invoice_data.get("buyerNTNCNIC"),
                buyer_ntn=invoice_data.get("buyerNTNCNIC"),
                buyer_phone="",
                buyer_province=invoice_data.get("buyerProvince"),
                buyer_registration_type=invoice_data.get("buyerRegistrationType"),
                environment_used=settings_service.get_active_environment(),
                base_url_used=active_settings.get("base_url"),
                pct_code_used="",
                tax_rate_used=18.0,
                total_sale_value=0.0,
                total_tax_charged=0.0,
                total_further_tax=0.0,
                total_quantity=0.0,
                total_amount=0.0,
                discount_used=0.0,
                payment_mode="",
                fbr_response_code=str(result.get("status_code")),
                fbr_response_message=str(result.get("response", {}).get("error", "")) if result.get("status_code") != 200 else "",
                fbr_full_response=result.get("response"),
                is_successful_sync=200 <= result.get("status_code", 0) < 300
            )
            db.add(test_record)
            db.flush()  # Get test_record.id

            # Add test items
            for item in invoice_data.get("items", []):
                test_item = ScenarioTestItem(
                    test_record_id=test_record.id,
                    test_item_code="",
                    test_item_name=item.get("productDescription"),
                    test_pct_code="",
                    test_hs_code=item.get("hsCode"),
                    test_uom=item.get("uoM"),
                    test_quantity=item.get("quantity"),
                    test_tax_rate=18.0,
                    test_sale_value=item.get("fixedNotifiedValueOrRetailPrice"),
                    test_total_amount=item.get("totalValues"),
                    test_tax_charged=item.get("salesTaxApplicable"),
                    test_further_tax=item.get("furtherTax"),
                    test_discount=item.get("discount"),
                    test_sro_schedule_no=item.get("sroScheduleNo"),
                    test_fed_payable=item.get("fedPayable"),
                    test_sale_type=item.get("saleType"),
                    test_sro_item_serial_no=item.get("sroItemSerialNo"),
                    test_value_sales_excluding_st=item.get("valueSalesExcludingST"),
                    test_fixed_notified_value_or_retail_price=item.get("fixedNotifiedValueOrRetailPrice"),
                    test_sales_tax_withheld_at_source=item.get("salesTaxWithheldAtSource"),
                    test_extra_tax=str(item.get("extraTax")) if item.get("extraTax") is not None else ""
                )
                db.add(test_item)

            db.commit()
            self._add_log_entry("INFO", "Test result saved to database (strict data isolation maintained)")
        except Exception as e:
            logger.error(f"Failed to save test result: {e}", exc_info=True)
            self._add_log_entry("ERROR", f"Failed to save test result: {str(e)}")
        finally:
            db.close()

    def _run_test(self):
        try:
            # First generate and get JSON
            self._generate_json()
            json_text = self.json_output.toPlainText()
            invoice_data = json.loads(json_text)

            # Convert to the format expected by fbr_client
            fbr_invoice_data = {
                "invoice_number": f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "invoice_type": invoice_data.get("invoiceType"),
                "invoice_date": invoice_data.get("invoiceDate"),
                "invoice_ref_no": invoice_data.get("invoiceRefNo"),
                "scenario_id": invoice_data.get("scenarioId"),
                "seller_province": invoice_data.get("sellerProvince"),
                "seller_address": invoice_data.get("sellerAddress"),
                "buyer_name": invoice_data.get("buyerBusinessName"),
                "buyer_cnic": invoice_data.get("buyerNTNCNIC"),
                "buyer_ntn": invoice_data.get("buyerNTNCNIC"),
                "buyer_phone": "",
                "buyer_address": invoice_data.get("buyerAddress"),
                "buyer_province": invoice_data.get("buyerProvince"),
                "buyer_registration_type": invoice_data.get("buyerRegistrationType"),
                "payment_mode": "Cash",
                "discount": 0.0,
                "total_sale_value": 0.0,
                "total_tax_charged": 0.0,
                "total_further_tax": 0.0,
                "total_quantity": 0.0,
                "total_amount": 0.0,
                "items": []
            }

            for item in invoice_data.get("items", []):
                fbr_item = {
                    "item_code": "",
                    "item_name": item.get("productDescription"),
                    "pct_code": "",
                    "hs_code": item.get("hsCode"),
                    "uom": item.get("uoM"),
                    "quantity": item.get("quantity"),
                    "tax_rate": 18.0,
                    "sale_value": item.get("fixedNotifiedValueOrRetailPrice"),
                    "total_amount": item.get("totalValues"),
                    "tax_charged": item.get("salesTaxApplicable"),
                    "further_tax": item.get("furtherTax"),
                    "discount": item.get("discount"),
                    "total_values": item.get("totalValues"),
                    "value_sales_excluding_st": item.get("valueSalesExcludingST"),
                    "fixed_notified_value_or_retail_price": item.get("fixedNotifiedValueOrRetailPrice"),
                    "sales_tax_withheld_at_source": item.get("salesTaxWithheldAtSource"),
                    "extra_tax": item.get("extraTax"),
                    "sro_schedule_no": item.get("sroScheduleNo"),
                    "fed_payable": item.get("fedPayable"),
                    "sale_type": item.get("saleType"),
                    "sro_item_serial_no": item.get("sroItemSerialNo")
                }
                fbr_invoice_data["items"].append(fbr_item)

            motorcycle_model = self.model_combo.currentText() if self.model_combo.currentIndex() > 0 else ""

            self._add_log_entry("INFO", "Starting scenario test...")
            self.test_btn.setEnabled(False)
            self.test_btn.setText("Running...")

            self.worker = ScenarioTestWorker(fbr_invoice_data, motorcycle_model)
            self.worker.log.connect(lambda msg: self._add_log_entry("INFO", msg))
            self.worker.finished.connect(self._on_test_finished)
            self.worker.start()

        except Exception as e:
            self._add_log_entry("ERROR", str(e))
            QMessageBox.critical(self, "Error", str(e))

    def _on_test_finished(self, result, invoice_data):
        self.test_btn.setEnabled(True)
        self.test_btn.setText("Test Scenario")
        status_code = result.get("status_code", 0)
        response = result.get("response", {})
        message = f"Status Code: {status_code} | Response: {response}"
        msg_type = "INFO" if 200 <= status_code < 300 else "ERROR"
        self._add_log_entry(msg_type, message)

        # Save test result to database
        motorcycle_model = self.model_combo.currentText() if self.model_combo.currentIndex() > 0 else ""
        self._save_test_result(result, invoice_data, motorcycle_model)
