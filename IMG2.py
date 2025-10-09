# Bảng prompts
        self.table = QTableWidget(0, 3)  # Thêm cột thứ 3 cho style đã áp dụng
        self.table.setHorizontalHeaderLabels(["#", "Prompt", "Style đã áp dụng"])
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(2, 200)
        self.table.horizontalHeader().setStretchLastSection(True)
        prompts_layout.addWidget(self.table)
        
        # Nút điều khiển
        controls_layout = QHBoxLayout()
        
        # Nút Generate
        self.gen_btn = QPushButton("🚀 Bắt đầu Generate")
        self.gen_btn.setStyleSheet("font-weight: bold; padding: 10px; background-color: #34A853;")
        self.gen_btn.clicked.connect(self.start_generation)
        controls_layout.addWidget(self.gen_btn)
        
        # Thanh tiến trình
        self.progress = QProgressBar()
        controls_layout.addWidget(self.progress)
        
        prompts_layout.addLayout(controls_layout)
        
        # Tab Log
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)
        
        # Text edit cho log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        
        # Nút xóa log
        clear_log_btn = QPushButton("Xóa Log")
        clear_log_btn.clicked.connect(self.clear_log)
        log_layout.addWidget(clear_log_btn)
        
        # Tab Kết quả
        results_tab = QWidget()
        results_layout = QVBoxLayout(results_tab)
        
        # Danh sách kết quả
        self.results_list = QListWidget()
        self.results_list.setAlternatingRowColors(True)
        results_layout.addWidget(self.results_list)
        
        # Nút mở thư mục kết quả
        open_results_btn = QPushButton("Mở thư mục kết quả")
        open_results_btn.clicked.connect(self.open_results_folder)
        results_layout.addWidget(open_results_btn)
        
        # Thêm các tab vào TabWidget
        right_tab.addTab(prompts_tab, "📝 Prompts")
        right_tab.addTab(log_tab, "📋 Log")
        right_tab.addTab(results_tab, "🖼️ Kết quả")
        
        # Thêm TabWidget vào layout
        right_layout.addWidget(right_tab)
        
        return right_panel
    
    def _create_menu(self):
        """Tạo menu cho ứng dụng."""
        menubar = self.menuBar()
        
        # Menu File
        file_menu = menubar.addMenu("&File")
        
        open_action = QAction("&Mở file Prompts", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.sel_input)
        file_menu.addAction(open_action)
        
        save_config_action = QAction("&Lưu cấu hình", self)
        save_config_action.setShortcut("Ctrl+S")
        save_config_action.triggered.connect(self._save_settings)
        file_menu.addAction(save_config_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("&Thoát", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Menu Tools
        tools_menu = menubar.addMenu("&Công cụ")
        
        load_voices_action = QAction("&Kiểm tra kết nối", self)
        load_voices_action.triggered.connect(self._init_vertex)
        tools_menu.addAction(load_voices_action)
        
        clear_table_action = QAction("&Xóa bảng Prompts", self)
        clear_table_action.triggered.connect(self.clear_table)
        tools_menu.addAction(clear_table_action)
        
        # Menu Help
        help_menu = menubar.addMenu("&Trợ giúp")
        
        about_action = QAction("&Thông tin", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _create_toolbar(self):
        """Tạo thanh công cụ cho ứng dụng."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # Nút mở file prompts
        open_action = QAction(self.style().standardIcon(QStyle.SP_FileDialogStart), "Mở file Prompts", self)
        open_action.triggered.connect(self.sel_input)
        toolbar.addAction(open_action)
        
        # Nút chọn thư mục output
        output_action = QAction(self.style().standardIcon(QStyle.SP_DirIcon), "Chọn thư mục Output", self)
        output_action.triggered.connect(self.sel_output)
        toolbar.addAction(output_action)
        
        toolbar.addSeparator()
        
        # Nút kiểm tra kết nối
        connect_action = QAction(self.style().standardIcon(QStyle.SP_BrowserReload), "Kiểm tra kết nối", self)
        connect_action.triggered.connect(self._init_vertex)
        toolbar.addAction(connect_action)
        
        toolbar.addSeparator()
        
        # Nút bắt đầu tạo ảnh
        gen_action = QAction(self.style().standardIcon(QStyle.SP_MediaPlay), "Bắt đầu Generate", self)
        gen_action.triggered.connect(self.start_generation)
        toolbar.addAction(gen_action)
    
    def _update_style_preview(self):
        """Cập nhật xem trước của prompt với style."""
        style_key = self.style_cmb.currentData()
        if not style_key or style_key == "none":
            self.style_preview.clear()
            return
            
        style_text = self.style_cmb.currentText().split('(')[0].strip()
        method_idx = self.style_method_cmb.currentIndex()
        
        # Lấy một prompt từ bảng để làm mẫu
        sample_prompt = "Mẫu prompt sẽ hiện ở đây"
        if self.table.rowCount() > 0:
            sample_prompt = self.table.item(0, 1).text()
        
        if method_idx == 0:  # Thêm vào prompt
            if ',' in sample_prompt:
                parts = sample_prompt.split(',', 1)
                preview_text = f"{parts[0]}, {style_text},{parts[1]}"
            else:
                preview_text = f"{sample_prompt}, {style_text}"
        elif method_idx == 1:  # Prefix
            preview_text = f"{style_text}, {sample_prompt}"
        elif method_idx == 2:  # Suffix
            preview_text = f"{sample_prompt}, {style_text}"
        else:
            preview_text = sample_prompt
            
        self.style_preview.setText(preview_text)
        
        # Highlight style trong preview
        cursor = self.style_preview.textCursor()
        cursor.setPosition(0)
        self.style_preview.setTextCursor(cursor)
        
        # Tìm và highlight style
        text = self.style_preview.toPlainText()
        style_pos = text.find(style_text)
        if style_pos >= 0:
            format = QTextCharFormat()
            format.setBackground(QColor(255, 255, 0, 100))  # Màu vàng nhạt
            format.setFontWeight(QFont.Bold)
            
            cursor = self.style_preview.textCursor()
            cursor.setPosition(style_pos)
            cursor.setPosition(style_pos + len(style_text), QTextCursor.KeepAnchor)
            
            self.style_preview.setTextCursor(cursor)
            cursor.mergeCharFormat(format)
            
            # Đặt lại vị trí con trỏ
            cursor.clearSelection()
            self.style_preview.setTextCursor(cursor)
    
    def clear_log(self):
        """Xóa nội dung log."""
        self.log_text.clear()
        self.log_message("Đã xóa log")
    
    def clear_table(self):
        """Xóa bảng prompts."""
        confirm = QMessageBox.question(
            self, 
            "Xác nhận", 
            "Bạn có chắc chắn muốn xóa tất cả prompts trong bảng?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            self.table.setRowCount(0)
            self.log_message("Đã xóa tất cả prompts")
    
    def open_results_folder(self):
        """Mở thư mục kết quả."""
        output_dir = self.out_ln.text().strip()
        if not output_dir or not os.path.isdir(output_dir):
            QMessageBox.warning(self, "Thư mục không tồn tại", "Vui lòng chọn thư mục output trước")
            return
            
        # Mở thư mục bằng lệnh hệ thống
        if sys.platform == 'win32':
            os.startfile(output_dir)
        elif sys.platform == 'darwin':  # macOS
            import subprocess
            subprocess.Popen(['open', output_dir])
        else:  # Linux
            import subprocess
            subprocess.Popen(['xdg-open', output_dir])
            
        self.log_message(f"Đã mở thư mục: {output_dir}")
    
    def show_about(self):
        """Hiển thị thông tin về ứng dụng."""
        QMessageBox.about(
            self,
            f"Thông tin - {APP_TITLE}",
            f"<h3>{APP_TITLE}</h3>"
            "<p>Ứng dụng tạo ảnh hàng loạt với Imagen trên Vertex AI.</p>"
            f"<p>Version: {APP_VERSION}</p>"
            "<p>Tính năng chính:</p>"
            "<ul>"
            "<li>Sử dụng vertexai.preview cho cả Imagen 3 và Imagen 4</li>"
            "<li>Hỗ trợ đầy đủ các model Imagen mới nhất</li>"
            "<li>Tùy chọn style ảnh: tranh sơn dầu, trắng đen, nét bút chì...</li>"
            "<li>Giao diện người dùng hiện đại và trực quan</li>"
            "<li>Tối ưu hoàn toàn cho Preview API</li>"
            "</ul>"
        )

    def _check_readiness(self):
        """Kiểm tra xem có thể bắt đầu tạo ảnh không."""
        ready = all([
            self.api_client is not None, 
            self.in_ln.text().strip(), 
            self.out_ln.text().strip(),
            self.table.rowCount() > 0
        ])
        
        self.gen_btn.setEnabled(ready)
        
        if not ready:
            self.gen_btn.setText("Vui lòng điền đủ thông tin...")
            self.gen_btn.setStyleSheet("font-weight: bold; padding: 10px; background-color: #A9A9A9;")
        else:
            self.gen_btn.setText("🚀 Bắt đầu Generate")
            self.gen_btn.setStyleSheet("font-weight: bold; padding: 10px; background-color: #34A853;")
            
    def _set_ui_enabled(self, enabled):
        """Bật/tắt các phần tử UI trong quá trình tạo ảnh."""
        # Lưu trạng thái của nút kết nối
        connect_btn_enabled = self.connect_btn.isEnabled()
        
        # Vô hiệu hóa/kích hoạt tất cả các widget nhập liệu
        for widget in self.findChildren(QWidget):
            if isinstance(widget, (QPushButton, QLineEdit, QComboBox, QSpinBox, QCheckBox, QTableWidget)):
                widget.setEnabled(enabled)
                
        # Đặc biệt xử lý nút kết nối
        self.connect_btn.setEnabled(enabled if enabled else connect_btn_enabled)
        
        # Thanh tiến trình luôn được kích hoạt
        self.progress.setEnabled(True)
        
        # Cập nhật trạng thái nút generate
        if not enabled:
            self.gen_btn.setText("Đang Generate...")
            self.gen_btn.setStyleSheet("font-weight: bold; padding: 10px; background-color: #f4b400;")
        else:
            self._check_readiness()
            
    def log_message(self, message):
        """Ghi log vào widget log và thanh trạng thái."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        
        # Thêm vào widget log
        self.log_text.append(formatted_message)
        
        # Di chuyển con trỏ xuống cuối
        self.log_text.moveCursor(QTextCursor.End)
        
        # Cập nhật thanh trạng thái
        self.statusBar().showMessage(message, 5000)  # Hiển thị trong 5 giây
        
    def _init_vertex(self):
        """Khởi tạo kết nối với Vertex AI."""
        json_key_path = self.json_ln.text().strip()
        
        if not json_key_path or not os.path.exists(json_key_path):
            QMessageBox.warning(
                self, 
                "Lỗi file JSON", 
                "Vui lòng chọn một file JSON hợp lệ."
            )
            return
            
        # Cập nhật UI
        self.connect_btn.setText("Đang kết nối...")
        self.connect_btn.setEnabled(False)
        self.log_message("Đang kết nối với Vertex AI...")
        QApplication.processEvents()
        
        try:
            # Tạo credentials và khởi tạo Vertex AI
            creds = service_account.Credentials.from_service_account_file(json_key_path)
            vertexai.init(project=creds.project_id, location="us-central1", credentials=creds)
            
            # Lấy model đã chọn
            model_name = self.model_cmb.currentText()
            
            # Tạo client
            self.api_client = ImageGenerationModel.from_pretrained(model_name)
            
            # Thông báo thành công
            success_msg = f"Đã kết nối thành công với model '{model_name}'!"
            QMessageBox.information(self, "Thành công", success_msg)
            self.log_message(success_msg)
            
            # Cập nhật UI
            self.connect_btn.setStyleSheet("background-color: #34A853;")
            self.connect_btn.setText("✅ Đã kết nối")
            
        except Exception as e:
            # Xử lý lỗi
            self.api_client = None
            error_msg = str(e)
            
            # Cung cấp gợi ý dựa trên loại lỗi
            if "404" in error_msg:
                error_msg += f"\n\n💡 Model '{model_name}' có thể chưa có trong region us-central1."
            elif "403" in error_msg:
                error_msg += f"\n\n💡 Không có quyền truy cập. Kiểm tra Vertex AI API và quyền IAM."
                
            # Hiển thị thông báo lỗi
            QMessageBox.critical(self, "Lỗi kết nối", f"Không thể kết nối:\n\n{error_msg}")
            self.log_message(f"Lỗi kết nối: {error_msg}")
            
            # Cập nhật UI
            self.connect_btn.setStyleSheet("")
            self.connect_btn.setText("Thử lại kết nối")
            
        finally:
            # Kích hoạt lại nút kết nối
            self.connect_btn.setEnabled(True)
            
            # Kiểm tra lại trạng thái sẵn sàng
            self._check_readiness()

    def start_generation(self):
        """Bắt đầu quá trình tạo ảnh."""
        # Kiểm tra nếu chưa kết nối API
        if self.api_client is None:
            QMessageBox.warning(
                self, 
                "Chưa kết nối", 
                "Vui lòng kết nối với API trước khi generate."
            )
            return
            
        # Kiểm tra nếu bảng prompts trống
        n_prompt = self.table.rowCount()
        if n_prompt == 0:
            QMessageBox.warning(
                self, 
                "Trống", 
                "Bảng prompts đang trống."
            )
            return
            
        # Vô hiệu hóa UI trong quá trình tạo ảnh
        self._set_ui_enabled(False)
        
        # Thiết lập số luồng tối đa
        self.threadpool.setMaxThreadCount(self.thread_spin.value())
        
        # Khởi tạo các biến trạng thái
        self.tasks_to_run = n_prompt
        self.completed_count = 0
        self.successful_files = []
        self.failed_tasks = []
        self.results_list.clear()
        
        # Thiết lập thanh tiến trình
        self.progress.setRange(0, self.tasks_to_run)
        self.progress.setValue(0)
        
        # Đặt lại màu nền của các hàng trong bảng
        white_brush = QColor(Qt.white)
        for r in range(n_prompt):
            for c in range(self.table.columnCount()):
                if self.table.item(r, c):
                    self.table.item(r, c).setBackground(white_brush)
        
        # Tạo cấu hình cho tác vụ
        config = {
            'json_path': self.json_ln.text().strip(),
            'out_dir': self.out_ln.text().strip(),
            'n_img': self.n_img.value(),
            'lock_seed': self.seed_chk.isChecked(),
            'base_seed': random.randint(0, 2**31 - 1),
            'aspect_ratio': self.aspect_cmb.currentText(),
            'negative_prompt': self.neg_prompt_ln.text().strip(),
            'model_name': self.model_cmb.currentText(),
            'person_generation': self.person_gen_cmb.currentText(),
            'safety_filter_level': self.safety_filter_cmb.currentText(),
            'style': self.style_cmb.currentData(),
            'style_method': self.style_method_cmb.currentIndex()
        }
        
        self.log_message(f"Bắt đầu tạo ảnh cho {n_prompt} prompts với model {config['model_name']}")
        
        # Cập nhật cột style áp dụng
        style_name = self.style_cmb.currentText()
        if config['style'] != "none":
            for r in range(n_prompt):
                if not self.table.item(r, 2):
                    self.table.setItem(r, 2, QTableWidgetItem(style_name))
                else:
                    self.table.item(r, 2).setText(style_name)
        
        # Tạo và chạy các tác vụ tạo ảnh
        for r in range(n_prompt):
            prompt_data = (
                int(self.table.item(r, 0).text()), 
                self.table.item(r, 1).text()
            )
            
            task = ImageTask(self.api_client, config, prompt_data)
            task.signals.finished.connect(self.on_task_finished)
            task.signals.progress.connect(self.log_message)
            
            self.threadpool.start(task)

    def on_task_finished(self, result):
        """Xử lý khi một tác vụ tạo ảnh hoàn thành."""
        # Cập nhật số lượng tác vụ đã hoàn thành
        self.completed_count += 1
        self.progress.setValue(self.completed_count)
        
        # Xử lý kết quả
        if result['success']:
            # Thêm các file thành công vào danh sách
            self.successful_files.extend(result['data'])
            
            # Đặt màu nền xanh cho hàng thành công
            brush = QColor("#D4EDDA")  # Màu xanh lá nhạt
            
            # Thêm vào danh sách kết quả
            for path in result['data']:
                item = QListWidgetItem(f"✅ Prompt #{result['idx']:04d}: {os.path.basename(path)}")
                item.setToolTip(path)
                self.results_list.addItem(item)
                
            # Log thông báo
            self.log_message(f"✅ Prompt #{result['idx']:04d}: Đã tạo thành công {len(result['data'])} ảnh")
            
        else:
            # Thêm thông tin lỗi vào danh sách
            self.failed_tasks.append(result['data'])
            
            # Đặt màu nền đỏ cho hàng thất bại
            brush = QColor("#F8D7DA")  # Màu đỏ nhạt
            
            # Thêm vào danh sách kết quả
            item = QListWidgetItem(f"❌ Prompt #{result['idx']:04d}: Lỗi")
            item.setToolTip(result['data'])
            self.results_list.addItem(item)
            
            # Log thông báo
            self.log_message(f"❌ Prompt #{result['idx']:04d}: {result['data']}")
            
        # Cập nhật màu nền cho hàng tương ứng
        for r in range(self.table.rowCount()):
            if int(self.table.item(r, 0).text()) == result['idx']:
                for c in range(self.table.columnCount()):
                    if self.table.item(r, c):
                        self.table.item(r, c).setBackground(brush)
                break
                
        # Kiểm tra nếu tất cả tác vụ đã hoàn thành
        if self.completed_count >= self.tasks_to_run:
            self.on_all_tasks_finished()

    def on_all_tasks_finished(self):
        """Xử lý khi tất cả tác vụ tạo ảnh đã hoàn thành."""
        # Kích hoạt lại UI
        self._set_ui_enabled(True)
        
        # Lưu cài đặt
        self._save_settings()
        
        # Thư mục đầu ra
        out_dir = self.out_ln.text().strip()
        
        # Tạo thông báo kết quả
        message = (f"Hoàn tất!\n\n"
                  f"- Thành công: {len(self.successful_files)} ảnh\n"
                  f"- Thất bại: {len(self.failed_tasks)} prompts\n"
                  f"- Thư mục output: {out_dir}")
        
        # Xử lý các lỗi (nếu có)
        if self.failed_tasks:
            log_path = Path(out_dir) / f"error_log_{datetime.now():%Y%m%d_%H%M%S}.txt"
            log_path.write_text("\n\n".join(self.failed_tasks), encoding="utf-8")
            message += f"\n\nChi tiết lỗi đã được ghi vào:\n{log_path}"
            
        # Hiển thị thông báo kết quả
        QMessageBox.information(self, "Hoàn tất", message)
        
        # Log thông báo
        self.log_message(f"Đã hoàn tất việc tạo ảnh: {len(self.successful_files)} thành công, {len(self.failed_tasks)} thất bại")

    def sel_json(self):
        """Chọn file JSON chứa khóa API."""
        fn, _ = QFileDialog.getOpenFileName(
            self, 
            "Chọn Khoá JSON", 
            "", 
            "JSON files (*.json)"
        )
        
        if fn:
            self.json_ln.setText(fn)
            self.log_message(f"Đã chọn file khóa API: {os.path.basename(fn)}")
            
    def sel_input(self):
        """Chọn file input chứa các prompts."""
        fn, _ = QFileDialog.getOpenFileName(
            self, 
            "Chọn file Prompts", 
            "", 
            "Text/Excel (*.txt *.xlsx *.xls)"
        )
        
        if not fn:
            return
            
        self.in_ln.setText(fn)
        
        try:
            # Đọc file input
            if fn.lower().endswith(".txt"):
                # Đọc file văn bản
                texts = [x.strip() for x in Path(fn).read_text(encoding="utf-8").splitlines() if x.strip()]
            else:
                # Đọc file Excel
                df = pd.read_excel(fn, header=None)
                texts = [str(x).strip() for x in df[0].dropna() if str(x).strip()]
                
            # Điền vào bảng
            self._fill_table(texts)
            
            # Log thông báo
            self.log_message(f"Đã tải {len(texts)} prompts từ file: {os.path.basename(fn)}")
            
        except Exception as e:
            # Xử lý lỗi
            error_msg = f"Không thể đọc file input: {str(e)}"
            QMessageBox.critical(self, "Lỗi đọc file", error_msg)
            self.log_message(f"Lỗi: {error_msg}")
            
        # Kiểm tra lại trạng thái sẵn sàng
        self._check_readiness()

    def _fill_table(self, prompts):
        """Điền danh sách prompts vào bảng."""
        # Xóa bảng hiện tại
        self.table.setRowCount(0)
        
        # Tạo bảng mới với số hàng bằng số lượng prompts
        self.table.setRowCount(len(prompts))
        
        # Điền dữ liệu vào bảng
        for i, p in enumerate(prompts):
            # Cột số thứ tự
            self.table.setItem(i, 0, QTableWidgetItem(f"{i + 1:04d}"))
            
            # Cột prompt
            self.table.setItem(i, 1, QTableWidgetItem(p))
            
            # Cột style (để trống)
            self.table.setItem(i, 2, QTableWidgetItem(""))
            
        # Điều chỉnh kích thước hàng
        self.table.resizeRowsToContents()
        
        # Cập nhật preview style
        self._update_style_preview()

    def sel_output(self):
        """Chọn thư mục output để lưu ảnh."""
        d = QFileDialog.getExistingDirectory(
            self, 
            "Chọn thư mục Output"
        )
        
        if d:
            self.out_ln.setText(d)
            self.log_message(f"Đã chọn thư mục output: {d}")
            
        # Kiểm tra lại trạng thái sẵn sàng
        self._check_readiness()
        
    def _load_settings(self):
        """Tải cài đặt từ file."""
        s = self.settings
        
        # Cài đặt kết nối
        self.json_ln.setText(s.value("auth/json_path", ""))
        
        # Cài đặt I/O
        self.in_ln.setText(s.value("io/input_file", ""))
        self.out_ln.setText(s.value("io/output_dir", ""))
        
        # Cài đặt tạo ảnh
        model_idx = self.model_cmb.findText(s.value("gen/model", "imagen-3.0-generate-002"))
        if model_idx != -1:
            self.model_cmb.setCurrentIndex(model_idx)
            
        aspect_idx = self.aspect_cmb.findText(s.value("gen/aspect_ratio", "1:1"))
        if aspect_idx != -1:
            self.aspect_cmb.setCurrentIndex(aspect_idx)
            
        self.n_img.setValue(int(s.value("gen/n_img", 1)))
        self.seed_chk.setChecked(s.value("gen/lock_seed", "false") == "true")
        self.neg_prompt_ln.setText(s.value("gen/negative_prompt", ""))
        self.thread_spin.setValue(int(s.value("gen/threads", 1)))
        
        # Cài đặt style
        style_idx = 0
        style_key = s.value("style/style_key", "none")
        for i in range(self.style_cmb.count()):
            if self.style_cmb.itemData(i) == style_key:
                style_idx = i
                break
        self.style_cmb.setCurrentIndex(style_idx)
        
        self.style_method_cmb.setCurrentIndex(int(s.value("style/method", 0)))
        
        # Cài đặt nâng cao
        self.person_gen_cmb.setCurrentText(s.value("advanced/person_generation", ""))
        self.safety_filter_cmb.setCurrentText(s.value("advanced/safety_filter", ""))
        
        # Nếu có file input, tải các prompts
        input_file = self.in_ln.text().strip()
        if input_file and os.path.exists(input_file):
            try:
                if input_file.lower().endswith(".txt"):
                    texts = [x.strip() for x in Path(input_file).read_text(encoding="utf-8").splitlines() if x.strip()]
                else:
                    df = pd.read_excel(input_file, header=None)
                    texts = [str(x).strip() for x in df[0].dropna() if str(x).strip()]
                self._fill_table(texts)
            except Exception as e:
                self.log_message(f"Lỗi khi tải file input: {str(e)}")
                
        # Log thông báo
        self.log_message("Đã tải cài đặt từ file")

    def _save_settings(self):
        """Lưu cài đặt vào file."""
        s = self.settings
        
        # Cài đặt kết nối
        s.setValue("auth/json_path", self.json_ln.text())
        
        # Cài đặt I/O
        s.setValue("io/input_file", self.in_ln.text())
        s.setValue("io/output_dir", self.out_ln.text())
        
        # Cài đặt tạo ảnh
        s.setValue("gen/model", self.model_cmb.currentText())
        s.setValue("gen/aspect_ratio", self.aspect_cmb.currentText())
        s.setValue("gen/n_img", self.n_img.value())
        s.setValue("gen/lock_seed", "true" if self.seed_chk.isChecked() else "false")
        s.setValue("gen/negative_prompt", self.neg_prompt_ln.text())
        s.setValue("gen/threads", self.thread_spin.value())
        
        # Cài đặt style
        s.setValue("style/style_key", self.style_cmb.currentData())
        s.setValue("style/method", self.style_method_cmb.currentIndex())
        
        # Cài đặt nâng cao
        s.setValue("advanced/person_generation", self.person_gen_cmb.currentText())
        s.setValue("advanced/safety_filter", self.safety_filter_cmb.currentText())
        
        # Log thông báo
        self.log_message("Đã lưu cài đặt vào file")

    def closeEvent(self, event):
        """Xử lý sự kiện đóng cửa sổ."""
        self._save_settings()
        event.accept()

# =============================================================================
# CHƯƠNG TRÌNH CHÍNH
# =============================================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Thiết lập style
    app.setStyle("Fusion")
    
    try:
        # Khởi tạo và hiển thị cửa sổ chính
        win = ImagenApp()
        win.show()
        
        # Chạy vòng lặp sự kiện
        sys.exit(app.exec_())
        
    except Exception as e:
        # Xử lý lỗi nghiêm trọng
        error_message = f"Đã xảy ra lỗi không thể phục hồi khi khởi động:\n\n{traceback.format_exc()}"
        
        QMessageBox.critical(
            None, 
            "Lỗi Khởi Động Nghiêm Trọng", 
            error_message
        )
        
        # Ghi log lỗi
        try:
            with open("error_log.txt", "w", encoding="utf-8") as f:
                f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]\n")
                f.write(error_message)
        except:
            pass
            
        sys.exit(1)#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Imagen on Vertex AI – GUI batch generator (v3.0 - Enhanced Style Edition)
- Sử dụng vertexai.preview cho cả Imagen 3 và Imagen 4.
- Hỗ trợ đầy đủ các model Imagen mới nhất.
- Thêm lựa chọn style ảnh: tranh sơn dầu, trắng đen, nét bút chì...
- Giao diện người dùng hiện đại và trực quan hơn.
- Tối ưu hoàn toàn cho Preview API.
"""

import os
import sys
import re
import json
import random
import time
import pandas as pd
import traceback
from pathlib import Path
from datetime import datetime

# --- An toàn khi import thư viện ---
try:
    from PyQt5.QtWidgets import QApplication, QMessageBox
except ImportError:
    print("LỖI: PyQt5 chưa được cài đặt. Vui lòng chạy: pip install PyQt5")
    sys.exit(1)

try:
    from PyQt5.QtCore import (Qt, QSettings, QObject, pyqtSignal, QRunnable, 
                             pyqtSlot, QThreadPool, QSize, QTimer)
    from PyQt5.QtGui import (QColor, QPalette, QIcon, QFont, QPixmap, 
                            QTextCursor, QTextCharFormat)
    from PyQt5.QtWidgets import (QWidget, QLabel, QLineEdit, QPushButton, QFileDialog, 
                                QComboBox, QTableWidget, QTableWidgetItem, QProgressBar, 
                                QGridLayout, QGroupBox, QFormLayout, QSpinBox, QCheckBox,
                                QMainWindow, QSplitter, QVBoxLayout, QHBoxLayout, 
                                QTabWidget, QStatusBar, QMenu, QAction, QToolBar, 
                                QStyle, QSizePolicy, QFrame, QTextEdit, QRadioButton,
                                QButtonGroup, QScrollArea, QListWidget, QListWidgetItem,
                                QToolTip, QColorDialog)
    
    from google.oauth2 import service_account
    import vertexai
    
    # Ưu tiên sử dụng Preview API
    try:
        from vertexai.preview.vision_models import ImageGenerationModel
        USING_PREVIEW = True
        print("✅ Sử dụng Preview API (khuyến nghị cho Imagen 3 & 4)")
    except ImportError:
        from vertexai.vision_models import ImageGenerationModel
        USING_PREVIEW = False
        print("⚠️ Sử dụng Stable API (fallback)")
    
except ImportError as e:
    QMessageBox.critical(None, "Thiếu thư viện", 
                        f"Không thể import một thư viện cần thiết.\nLỗi: {e}\n\n"
                        f"Vui lòng chạy: pip install --upgrade google-cloud-aiplatform")
    sys.exit(1)

# ---------- Constants & Helpers ----------

APP_VERSION = "3.0"
APP_TITLE = f"Imagen Batch Generator – Vertex AI (v{APP_VERSION} - Enhanced Style Edition)"
SETTINGS_GROUP = "ImagenAppV3"

# Các style hình ảnh có sẵn
IMAGE_STYLES = {
    "none": "Không áp dụng style (mặc định)",
    "oil_painting": "Tranh sơn dầu (Oil painting)",
    "watercolor": "Tranh màu nước (Watercolor)",
    "pencil_sketch": "Nét bút chì (Pencil sketch)",
    "black_and_white": "Đen trắng (Black and white)",
    "vintage": "Phong cách cổ điển (Vintage)",
    "cartoon": "Phong cách hoạt hình (Cartoon)",
    "pop_art": "Nghệ thuật Pop (Pop art)",
    "cubism": "Lập thể (Cubism)",
    "minimalist": "Tối giản (Minimalist)",
    "digital_art": "Nghệ thuật kỹ thuật số (Digital art)",
    "anime": "Anime/Manga",
    "3d_render": "Đồ họa 3D (3D render)",
    "pixel_art": "Pixel art",
    "vector_art": "Vector art",
    "surreal": "Siêu thực (Surrealism)",
    "impressionist": "Ấn tượng (Impressionism)",
    "photorealistic": "Chân thực như ảnh (Photorealistic)",
    "cinematic": "Điện ảnh (Cinematic)",
    "isometric": "Đồng phối cảnh (Isometric)"
}

# Tùy chọn chọn phương pháp áp dụng style
STYLE_APPLICATION_METHODS = [
    "Thêm vào prompt (đề xuất)",
    "Sử dụng prefix (thêm vào đầu)",
    "Sử dụng suffix (thêm vào cuối)"
]

# Danh sách models của Imagen
IMAGEN_MODELS = [
    # Imagen 4
    "imagen-4.0-ultra-generate-exp-05-20",
    "imagen-4.0-generate-preview-05-20",
    # Imagen 3 
    "imagen-3.0-generate-002",
    "imagen-3.0-fast",
    # Legacy
    "imagegeneration@006"
]

# Tỷ lệ khung hình
ASPECT_RATIOS = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"]

# Tùy chọn bộ lọc người
PERSON_GENERATION_OPTIONS = [
    "", 
    "dont_allow",
    "allow_adult",
    "allow_minor",
    "allow_all"
]

# Tùy chọn bộ lọc an toàn
SAFETY_FILTER_OPTIONS = [
    "",
    "block_most",
    "block_some", 
    "block_few",
    "block_fewest"
]

# ---------- Worker & Task Classes ----------

class TaskSignals(QObject):
    """Tín hiệu cho các tác vụ tạo ảnh."""
    finished = pyqtSignal(dict)
    progress = pyqtSignal(str)  # Để báo cáo tiến độ

class ImageTask(QRunnable):
    """Tác vụ tạo ảnh từ prompt."""
    def __init__(self, client, config, prompt_data):
        super().__init__()
        # Client được truyền vào nhưng không dùng, sẽ tạo mới trong thread
        self.config = config
        self.prompt_data = prompt_data
        self.signals = TaskSignals()

    @pyqtSlot()
    def run(self):
        # Báo cáo tiến độ
        idx, prompt_text = self.prompt_data
        self.signals.progress.emit(f"Đang xử lý prompt #{idx:04d}...")
        
        # Delay để tránh vượt quota
        delay_time = random.uniform(2.0, 4.0) if "imagen-4" in self.config['model_name'] else random.uniform(1.0, 2.5)
        time.sleep(delay_time)
        
        # Áp dụng style nếu được chọn
        processed_prompt = self._apply_style(prompt_text)
        
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Phải khởi tạo lại trong thread
                creds = service_account.Credentials.from_service_account_file(self.config['json_path'])
                vertexai.init(project=creds.project_id, location="us-central1", credentials=creds)
                client = ImageGenerationModel.from_pretrained(self.config['model_name'])

                model_name = self.config['model_name']
                is_modern_model = any(x in model_name for x in ["imagen-3", "imagen-4"])
                
                if self.config['lock_seed']:
                    sd = self.config['base_seed'] + idx
                else:
                    sd = random.randint(0, 2**31 - 1)
                
                params = {
                    'prompt': processed_prompt,
                    'number_of_images': self.config['n_img'],
                    'aspect_ratio': self.config['aspect_ratio'],
                    'seed': sd
                }
                
                if self.config['negative_prompt']:
                    params['negative_prompt'] = self.config['negative_prompt']
                
                if is_modern_model:
                    params['add_watermark'] = False
                    if self.config.get('person_generation'):
                        params['person_generation'] = self.config['person_generation']
                    if self.config.get('safety_filter_level'):
                        params['safety_filter_level'] = self.config['safety_filter_level']
                
                # Báo cáo tiến độ
                self.signals.progress.emit(f"Đang tạo ảnh cho prompt #{idx:04d}...")
                
                # Gọi API để tạo ảnh
                response = client.generate_images(**params)

                # Lưu các ảnh đã tạo
                paths = []
                for i, img_obj in enumerate(response, 1):
                    safe_prompt = re.sub(r'[\\/*?:"<>|]', "", prompt_text)[:40].strip()
                    fn = f"{idx:04d}_{safe_prompt}_img{i:02d}.png"
                    fp = Path(self.config['out_dir']) / fn
                    img_obj.save(location=str(fp), include_generation_parameters=True)
                    paths.append(str(fp))

                result = {'success': True, 'idx': idx, 'data': paths, 'prompt': prompt_text, 'processed_prompt': processed_prompt}
                break
                
            except Exception as e:
                retry_count += 1
                error_str = str(e)
                
                if "429" in error_str or "Quota exceeded" in error_str:
                    if retry_count < max_retries:
                        wait_time = retry_count * 20
                        self.signals.progress.emit(f"Quota vượt quá, đợi {wait_time}s cho prompt #{idx:04d}...")
                        time.sleep(wait_time)
                        continue
                        
                elif "404" in error_str or "not found" in error_str:
                    error_msg = f"Prompt #{idx:04d}: Model '{model_name}' không tồn tại hoặc cần quyền."
                    result = {'success': False, 'idx': idx, 'data': error_msg, 'prompt': prompt_text, 'processed_prompt': processed_prompt}
                    break
                    
                elif "403" in error_str or "permission" in error_str.lower():
                    error_msg = f"Prompt #{idx:04d}: Không có quyền truy cập model '{model_name}'."
                    result = {'success': False, 'idx': idx, 'data': error_msg, 'prompt': prompt_text, 'processed_prompt': processed_prompt}
                    break
                
                if retry_count >= max_retries:
                    error_msg = f"Prompt #{idx:04d}: Lỗi sau {retry_count} lần thử: {e}"
                    result = {'success': False, 'idx': idx, 'data': error_msg, 'prompt': prompt_text, 'processed_prompt': processed_prompt}
                    break
                else:
                    wait_time = retry_count * 5
                    self.signals.progress.emit(f"Đang thử lại prompt #{idx:04d}, đợi {wait_time}s...")
                    time.sleep(wait_time)

        self.signals.finished.emit(result)
        
    def _apply_style(self, prompt_text):
        """Áp dụng style cho prompt nếu có."""
        style_key = self.config.get('style')
        if not style_key or style_key == "none":
            return prompt_text
            
        style_text = IMAGE_STYLES[style_key]
        style_name = style_text.split('(')[0].strip()
        
        method = self.config.get('style_method', 0)
        
        if method == 0:  # Thêm vào prompt
            # Tìm vị trí tốt nhất để chèn style
            if ',' in prompt_text:
                parts = prompt_text.split(',', 1)
                return f"{parts[0]}, {style_name},{parts[1]}"
            else:
                return f"{prompt_text}, {style_name}"
                
        elif method == 1:  # Prefix
            return f"{style_name}, {prompt_text}"
            
        elif method == 2:  # Suffix
            return f"{prompt_text}, {style_name}"
            
        return prompt_text  # Mặc định


# ---------- Main App Class ----------
class ImagenApp(QMainWindow):
    """Ứng dụng tạo ảnh hàng loạt với Imagen trên Vertex AI."""
    def __init__(self):
        super().__init__()
        
        # Thiết lập cửa sổ chính
        api_info = "Preview API" if USING_PREVIEW else "Stable API"
        self.setWindowTitle(APP_TITLE)
        self.resize(1300, 900)
        
        # Khởi tạo các biến
        self.threadpool = QThreadPool.globalInstance()
        self.api_client = None
        self.tasks_to_run = 0
        self.completed_count = 0
        self.successful_files = []
        self.failed_tasks = []
        
        # Thiết lập UI
        self._setup_ui()
        
        # Tải cài đặt
        self.settings = QSettings("imagen_gui.ini", QSettings.IniFormat)
        self._load_settings()
        
        # Kiểm tra sẵn sàng
        self._check_readiness()
        
        # Hiển thị thanh trạng thái
        self.statusBar().showMessage("Sẵn sàng tạo ảnh với Imagen")

    def _setup_ui(self):
        """Thiết lập giao diện người dùng."""
        # Thiết lập stylesheet chung
        self.setStyleSheet("""
            QMainWindow, QWidget { background-color: #f8f9fa; font-size: 10pt; }
            QGroupBox { 
                font-weight: bold; 
                margin-top: 10px; 
                border: 1px solid #ddd; 
                border-radius: 5px; 
                padding: 10px;
                background-color: #ffffff;
            }
            QGroupBox::title { 
                subcontrol-origin: margin; 
                subcontrol-position: top left; 
                padding: 0 5px; 
                background-color: #ffffff;
            }
            QPushButton { 
                background-color: #4285F4; 
                color: white; 
                border: none; 
                padding: 8px 16px; 
                border-radius: 4px; 
                font-weight: bold; 
            }
            QPushButton:hover { background-color: #357ae8; }
            QPushButton:disabled { background-color: #cccccc; color: #666666; }
            QLineEdit, QComboBox, QSpinBox, QTextEdit { 
                padding: 8px; 
                border: 1px solid #cccccc; 
                border-radius: 4px; 
                background-color: #ffffff;
            }
            QTableWidget { 
                border: 1px solid #cccccc; 
                gridline-color: #e0e0e0; 
                background-color: #ffffff;
            }
            QTabWidget::pane { 
                border: 1px solid #cccccc; 
                border-radius: 4px; 
                padding: 5px; 
                background-color: #ffffff;
            }
            QTabBar::tab { 
                background-color: #f0f0f0; 
                border: 1px solid #cccccc; 
                border-bottom: none; 
                padding: 8px 12px; 
                margin-right: 2px; 
                border-top-left-radius: 4px; 
                border-top-right-radius: 4px; 
            }
            QTabBar::tab:selected { 
                background-color: #ffffff; 
                border-bottom: 1px solid #ffffff; 
            }
        """)
        
        # Widget chính
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout chính
        main_layout = QVBoxLayout(central_widget)
        
        # Tạo splitter để có thể điều chỉnh kích thước
        splitter = QSplitter(Qt.Horizontal)
        
        # Panel bên trái: Cài đặt
        left_panel = self._create_left_panel()
        
        # Panel bên phải: Bảng prompts và thanh tiến trình
        right_panel = self._create_right_panel()
        
        # Thêm các panel vào splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        
        # Thiết lập tỷ lệ ban đầu cho splitter
        splitter.setSizes([500, 800])
        
        # Thêm splitter vào layout chính
        main_layout.addWidget(splitter)
        
        # Tạo thanh trạng thái
        self.statusBar()
        
        # Tạo menu
        self._create_menu()
        
        # Tạo thanh công cụ
        self._create_toolbar()
        
    def _create_left_panel(self):
        """Tạo panel bên trái chứa các cài đặt."""
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(10)
        
        # Tạo TabWidget để tổ chức các nhóm cài đặt
        tab_widget = QTabWidget()
        
        # Tab 1: Kết nối API
        connection_tab = QWidget()
        connection_layout = QVBoxLayout(connection_tab)
        
        # Thông tin API
        api_info_group = QGroupBox("ℹ️ API Information")
        api_info_layout = QFormLayout(api_info_group)
        api_status = "✅ Preview API (Khuyến nghị)" if USING_PREVIEW else "⚠️ Stable API (Fallback)"
        api_info_layout.addRow("Trạng thái:", QLabel(api_status))
        if not USING_PREVIEW:
            warning_label = QLabel("Chạy: pip install --upgrade google-cloud-aiplatform")
            warning_label.setStyleSheet("color: orange; font-weight: bold;")
            api_info_layout.addRow("Cập nhật:", warning_label)
        connection_layout.addWidget(api_info_group)
        
        # Xác thực
        auth_group = QGroupBox("🔑 Authentication & Connection")
        auth_form = QFormLayout(auth_group)
        
        json_layout = QHBoxLayout()
        self.json_btn = QPushButton("Chọn Khoá JSON...")
        self.json_btn.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
        self.json_btn.clicked.connect(self.sel_json)
        self.json_ln = QLineEdit()
        self.json_ln.setPlaceholderText("Đường dẫn đến file service-account.json")
        json_layout.addWidget(self.json_btn)
        json_layout.addWidget(self.json_ln)
        auth_form.addRow(json_layout)
        
        # Model
        model_layout = QHBoxLayout()
        model_label = QLabel("Model:")
        self.model_cmb = QComboBox()
        self.model_cmb.addItems(IMAGEN_MODELS)
        self.model_cmb.setCurrentText("imagen-3.0-generate-002" if USING_PREVIEW else "imagegeneration@006")
        model_layout.addWidget(model_label)
        model_layout.addWidget(self.model_cmb)
        auth_form.addRow(model_layout)
        
        # Nút kết nối
        connect_layout = QHBoxLayout()
        self.connect_btn = QPushButton("Kiểm tra kết nối")
        self.connect_btn.setIcon(self.style().standardIcon(QStyle.SP_BrowserReload))
        self.connect_btn.clicked.connect(self._init_vertex)
        connect_layout.addWidget(self.connect_btn)
        auth_form.addRow(connect_layout)
        
        connection_layout.addWidget(auth_group)
        
        # I/O
        io_group = QGroupBox("📂 Input & Output")
        io_form = QFormLayout(io_group)
        
        # Input
        input_layout = QHBoxLayout()
        self.in_btn = QPushButton("Chọn file Prompts...")
        self.in_btn.setIcon(self.style().standardIcon(QStyle.SP_FileDialogStart))
        self.in_btn.clicked.connect(self.sel_input)
        self.in_ln = QLineEdit()
        self.in_ln.setReadOnly(True)
        self.in_ln.setPlaceholderText("Đường dẫn đến file prompts (.txt hoặc .xlsx)")
        input_layout.addWidget(self.in_btn)
        input_layout.addWidget(self.in_ln)
        io_form.addRow(input_layout)
        
        # Output
        output_layout = QHBoxLayout()
        self.out_btn = QPushButton("Chọn thư mục Output...")
        self.out_btn.setIcon(self.style().standardIcon(QStyle.SP_DirIcon))
        self.out_btn.clicked.connect(self.sel_output)
        self.out_ln = QLineEdit()
        self.out_ln.setReadOnly(True)
        self.out_ln.setPlaceholderText("Đường dẫn thư mục lưu ảnh")
        output_layout.addWidget(self.out_btn)
        output_layout.addWidget(self.out_ln)
        io_form.addRow(output_layout)
        
        connection_layout.addWidget(io_group)
        
        # Thêm khoảng trống co giãn ở cuối
        connection_layout.addStretch(1)
        
        # Tab 2: Cài đặt tạo ảnh
        generation_tab = QWidget()
        generation_layout = QVBoxLayout(generation_tab)
        
        # Cài đặt chung
        gen_group = QGroupBox("🖼️ Generation Settings")
        gen_form = QFormLayout(gen_group)
        
        # Tỷ lệ khung hình
        self.aspect_cmb = QComboBox()
        self.aspect_cmb.addItems(ASPECT_RATIOS)
        gen_form.addRow("Tỷ lệ khung hình:", self.aspect_cmb)
        
        # Số ảnh mỗi prompt
        self.n_img = QSpinBox()
        self.n_img.setRange(1, 4)
        self.n_img.setValue(1)
        gen_form.addRow("Ảnh / 1 Prompt:", self.n_img)
        
        # Seed
        seed_layout = QHBoxLayout()
        self.seed_chk = QCheckBox("Lock seed (giữ hình ảnh nhất quán)")
        self.seed_chk.setChecked(False)
        seed_layout.addWidget(self.seed_chk)
        gen_form.addRow(seed_layout)
        
        # Negative prompt
        neg_layout = QHBoxLayout()
        self.neg_prompt_ln = QLineEdit()
        self.neg_prompt_ln.setPlaceholderText("(Tùy chọn) Ví dụ: text, watermark, blurry")
        neg_layout.addWidget(self.neg_prompt_ln)
        gen_form.addRow("Negative Prompt:", neg_layout)
        
        # Số luồng đồng thời
        self.thread_spin = QSpinBox()
        self.thread_spin.setRange(1, 3)
        self.thread_spin.setValue(1)
        gen_form.addRow("Số luồng đồng thời:", self.thread_spin)
        
        generation_layout.addWidget(gen_group)
        
        # Nhóm cài đặt style ảnh (mới)
        style_group = QGroupBox("🎨 Image Style Settings")
        style_layout = QVBoxLayout(style_group)
        
        # Chọn style
        style_form = QFormLayout()
        self.style_cmb = QComboBox()
        for key, value in IMAGE_STYLES.items():
            self.style_cmb.addItem(value, key)
        style_form.addRow("Phong cách hình ảnh:", self.style_cmb)
        
        # Phương pháp áp dụng style
        self.style_method_cmb = QComboBox()
        self.style_method_cmb.addItems(STYLE_APPLICATION_METHODS)
        style_form.addRow("Phương pháp áp dụng:", self.style_method_cmb)
        
        # Thêm preview
        style_preview_label = QLabel("Xem trước prompt với style:")
        style_form.addRow(style_preview_label)
        
        self.style_preview = QTextEdit()
        self.style_preview.setReadOnly(True)
        self.style_preview.setMaximumHeight(80)
        self.style_preview.setPlaceholderText("Chọn style và nhập prompt để xem trước...")
        
        # Kết nối sự kiện để cập nhật preview
        self.style_cmb.currentIndexChanged.connect(self._update_style_preview)
        self.style_method_cmb.currentIndexChanged.connect(self._update_style_preview)
        
        style_form.addRow(self.style_preview)
        style_layout.addLayout(style_form)
        
        generation_layout.addWidget(style_group)
        
        # Nhóm cài đặt nâng cao
        advanced_group = QGroupBox("📷 Advanced Settings")
        advanced_form = QFormLayout(advanced_group)
        
        # Person Generation
        self.person_gen_cmb = QComboBox()
        self.person_gen_cmb.addItems(PERSON_GENERATION_OPTIONS)
        person_tooltip = ("Tùy chọn tạo hình ảnh người:\n"
                         "- dont_allow: Không cho phép người trong ảnh\n"
                         "- allow_adult: Chỉ cho phép người lớn\n"
                         "- allow_minor: Chỉ cho phép trẻ em\n"
                         "- allow_all: Cho phép cả người lớn và trẻ em")
        self.person_gen_cmb.setToolTip(person_tooltip)
        advanced_form.addRow("Person Generation:", self.person_gen_cmb)
        
        # Safety Filter Level
        self.safety_filter_cmb = QComboBox()
        self.safety_filter_cmb.addItems(SAFETY_FILTER_OPTIONS)
        safety_tooltip = ("Mức độ lọc nội dung:\n"
                         "- block_most: Chặn hầu hết nội dung nhạy cảm\n"
                         "- block_some: Chặn một số nội dung nhạy cảm\n"
                         "- block_few: Chặn ít nội dung nhạy cảm\n"
                         "- block_fewest: Chặn rất ít nội dung nhạy cảm")
        self.safety_filter_cmb.setToolTip(safety_tooltip)
        advanced_form.addRow("Safety Filter Level:", self.safety_filter_cmb)
        
        if not USING_PREVIEW: 
            advanced_group.setEnabled(False)
            advanced_group.setTitle("📷 Advanced Settings (Cần Preview API)")
            
        generation_layout.addWidget(advanced_group)
        
        # Thêm khoảng trống co giãn ở cuối
        generation_layout.addStretch(1)
        
        # Thêm các tab vào TabWidget
        tab_widget.addTab(connection_tab, "🔌 Kết nối & I/O")
        tab_widget.addTab(generation_tab, "⚙️ Cài đặt tạo ảnh")
        
        # Thêm TabWidget vào layout
        left_layout.addWidget(tab_widget)
        
        return left_panel
    
    def _create_right_panel(self):
        """Tạo panel bên phải chứa bảng prompts và log."""
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(10)
        
        # TabWidget cho bảng prompts và log
        right_tab = QTabWidget()
        
        # Tab Prompts
        prompts_tab = QWidget()
        prompts_layout = QVBoxLayout(prompts_tab)
        
        # Bảng prompts