import gradio as gr
import numpy as np
import soundfile as sf
import os
import sys

# Добавляем путь к бэкенду
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from data_manager import DataManager


class CommonVoiceApp:
    """Главный класс приложения Common Voice UI"""
    
    def __init__(self):
        # Получаем абсолютный путь к данным
        app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(app_dir, "data")
        print(f"[DEBUG] Инициализация приложения с data_dir: {data_dir}")
        self.data_manager = DataManager(data_dir)
        self.current_user = None  # Имя пользователя
        self.current_user_email = None  # Email пользователя
        self.current_audio_index = 0
        self.current_vote = None
        self.current_recording_id = None
        print(f"[DEBUG] DataManager инициализирован успешно")
        
    def login(self, email: str, password: str):
        """Авторизация пользователя"""
        if not email or not password:
            return "Введите email и пароль", None, gr.update(visible=True), gr.update(visible=False)
        
        print(f"[DEBUG] Попытка входа: email={email}")
        try:
            user_name = self.data_manager.login_user(email, password)
            print(f"[DEBUG] Результат входа: {user_name}")
            if user_name:
                self.current_user = user_name
                self.current_user_email = email  # Сохраняем email
                return f"Добро пожаловать, {user_name}!", user_name, gr.update(visible=False), gr.update(visible=True)
            else:
                return "Неверный email или пароль", None, gr.update(visible=True), gr.update(visible=False)
        except Exception as e:
            print(f"[ERROR] Ошибка при входе: {e}")
            return f"Ошибка: {str(e)}", None, gr.update(visible=True), gr.update(visible=False)
    
    def register(self, email: str, password: str, name: str):
        """Регистрация нового пользователя"""
        if not email or not password or not name:
            return "Заполните все поля"
        
        print(f"[DEBUG] Попытка регистрации: email={email}, name={name}")
        try:
            result = self.data_manager.register_user(email, password, name)
            print(f"[DEBUG] Результат регистрации: {result}")
            if result:
                return "Регистрация успешна! Теперь можете войти."
            else:
                return "Пользователь с таким email уже существует"
        except Exception as e:
            print(f"[ERROR] Ошибка при регистрации: {e}")
            return f"Ошибка: {str(e)}"
    
    def logout(self):
        """Выход из системы"""
        self.current_user = None
        self.current_user_email = None
        return "Вы вышли из системы", None, gr.update(visible=True), gr.update(visible=False)
    
    def get_text_for_speaking(self):
        """Получить текст для записи"""
        if not self.current_user:
            return "Необходимо войти в систему", None
            
        text_data = self.data_manager.get_text_for_recording(self.current_user)
        if text_data:
            self.current_recording_id = text_data['id']
            return text_data['text'], text_data['id']
        else:
            return "Нет доступных текстов для записи", None
    
    def save_recording(self, audio):
        """Сохранить аудиозапись"""
        if not self.current_user or not self.current_recording_id:
            return "❌ Ошибка: сначала получите текст для записи", None, None
            
        if audio is None:
            return "❌ Ошибка: нет аудиоданных. Убедитесь, что вы записали аудио.", None, None
            
        print(f"[DEBUG] Получены аудиоданные: {type(audio)}")
        
        try:
            # Проверяем формат данных
            if isinstance(audio, tuple) and len(audio) == 2:
                sample_rate, audio_data = audio
            else:
                return "❌ Ошибка: неверный формат аудиоданных", None, None
            
            print(f"[DEBUG] Sample rate: {sample_rate}, Audio shape: {audio_data.shape if hasattr(audio_data, 'shape') else 'no shape'}")
            
            # Проверяем, что есть данные
            if audio_data is None or (hasattr(audio_data, 'size') and audio_data.size == 0):
                return "❌ Ошибка: пустая аудиозапись", None, None
            
            # Нормализуем аудио
            if audio_data.dtype != np.float32:
                if np.issubdtype(audio_data.dtype, np.integer):
                    audio_data = audio_data.astype(np.float32) / np.iinfo(audio_data.dtype).max
                else:
                    audio_data = audio_data.astype(np.float32)
                
            self.data_manager.save_audio(self.current_recording_id, audio_data, sample_rate, self.current_user)
            
            # Получаем следующий текст
            next_text, next_id = self.get_text_for_speaking()
            if next_text and next_text != "Нет доступных текстов для записи":
                return f"✅ Запись сохранена!", next_text, None  # None очищает аудио поле
            else:
                return "✅ Запись сохранена! Все тексты записаны.", "Все тексты записаны! Добавьте новые тексты.", None
        except Exception as e:
            print(f"[ERROR] Ошибка при сохранении аудио: {e}")
            return f"❌ Ошибка при сохранении: {str(e)}", None, None
    
    def get_audio_for_listening(self, direction: str = "current"):
        """Получить аудио для прослушивания"""
        if not self.current_user or not self.current_user_email:
            return "Необходимо войти в систему", None, "", 0, 0, 0, None
            
        if direction == "next":
            self.current_audio_index += 1
        elif direction == "prev" and self.current_audio_index > 0:
            self.current_audio_index -= 1
            
        audio_data = self.data_manager.get_audio_for_listening(self.current_user_email, self.current_audio_index)
        
        if audio_data:
            return (
                audio_data['text'],
                audio_data['filepath'],
                f"Запись {self.current_audio_index + 1} из {audio_data['total']}",
                audio_data['up_votes'],
                audio_data['down_votes'],
                audio_data['id'],
                audio_data.get('user_vote')  # Добавляем информацию о голосе пользователя
            )
        else:
            return "Нет доступных аудиозаписей", None, "0 из 0", 0, 0, 0, None
    
    def vote_and_next(self, vote_type: str, audio_id: int):
        """Поставить оценку аудио и перейти к следующему"""
        if not self.current_user:
            return "Необходимо войти в систему", None, None, "", 0, 0, 0, None
            
        # Сохраняем голос
        if self.data_manager.vote_audio(audio_id, vote_type, self.current_user_email):
            # Переходим к следующему аудио
            self.current_audio_index += 1
            audio_data = self.data_manager.get_audio_for_listening(self.current_user_email, self.current_audio_index)
            
            if audio_data:
                return (
                    f"✅ Оценка '{vote_type}' сохранена!",
                    audio_data['text'],
                    audio_data['filepath'],
                    f"Запись {self.current_audio_index + 1} из {audio_data['total']}",
                    audio_data['up_votes'],
                    audio_data['down_votes'],
                    audio_data['id'],
                    audio_data.get('user_vote')
                )
            else:
                return (
                    f"✅ Оценка '{vote_type}' сохранена! Все аудио прослушаны.",
                    "Все аудиозаписи прослушаны! Отличная работа!",
                    None,
                    "Конец",
                    0, 0, 0, None
                )
        else:
            return "❌ Ошибка при сохранении оценки", None, None, "", 0, 0, 0, None
    

    
    def add_new_text(self, text: str):
        """Добавить новый текст"""
        if not self.current_user:
            return "Необходимо войти в систему", text
            
        if not text.strip():
            return "Введите текст", text
            
        try:
            record_id = self.data_manager.add_text(text.strip(), self.current_user)
            return f"Текст добавлен с ID {record_id}", ""
        except Exception as e:
            return f"Ошибка при добавлении текста: {str(e)}", text


def update_button_styles(up_votes, down_votes, user_vote):
    """Функция для обновления стилей кнопок с отладкой"""
    print(f"[DEBUG] update_button_styles: user_vote='{user_vote}', type={type(user_vote)}")
    
    up_variant = "primary" if user_vote == "up" else "secondary"
    down_variant = "stop" if user_vote == "down" else "secondary"
    
    print(f"[DEBUG] up_variant='{up_variant}', down_variant='{down_variant}'")
    
    return (
        f"👍 {up_votes} | 👎 {down_votes}",
        gr.update(variant=up_variant),
        gr.update(variant=down_variant)
    )

def create_interface():
    """Создать интерфейс Gradio"""
    app = CommonVoiceApp()
    
    with gr.Blocks(title="Common Voice UI", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🎤 Common Voice UI")
        gr.Markdown("Интерфейс для сбора и оценки голосовых данных")
        
        with gr.Accordion("📖 Инструкция по использованию", open=False):
            gr.Markdown("""
            ### Как пользоваться:
            
            1. **Войдите в систему** или зарегистрируйтесь (справа вверху)
            2. **🎤 Говорить**: Записывайте аудио для предложенных текстов
               - Нажмите "Получить текст" 
               - Нажмите кнопку записи и **разрешите доступ к микрофону**
               - Прочитайте текст вслух
               - Остановите запись и сохраните
            3. **👂 Послушать**: Оценивайте записи других пользователей  
            4. **✍️ Записать**: Добавляйте новые тексты для записи
            
            **⚠️ Важно:** Браузер запросит разрешение на использование микрофона - обязательно разрешите!
            """)
        
        # Состояние пользователя
        user_state = gr.State(value=None)
        current_audio_id = gr.State(value=0)
        current_user_vote = gr.State(value=None)
        
        # Верхняя панель с авторизацией
        with gr.Row():
            with gr.Column(scale=3):
                pass  # Пустое место
            with gr.Column(scale=1):
                with gr.Group() as login_panel:
                    gr.Markdown("### Вход")
                    login_message = gr.Markdown("")
                    login_email = gr.Textbox(label="Email", placeholder="your@email.com")
                    login_password = gr.Textbox(label="Пароль", type="password")
                    with gr.Row():
                        login_btn = gr.Button("Войти", variant="primary")
                        register_btn = gr.Button("Регистрация")
                
                with gr.Group(visible=False) as user_panel:
                    user_name_display = gr.Markdown("### Пользователь")
                    logout_btn = gr.Button("Выйти", variant="secondary")
        
        # Модальное окно регистрации
        with gr.Group(visible=False) as register_panel:
            gr.Markdown("### Регистрация")
            reg_email = gr.Textbox(label="Email")
            reg_password = gr.Textbox(label="Пароль", type="password")
            reg_name = gr.Textbox(label="Имя")
            with gr.Row():
                reg_submit_btn = gr.Button("Зарегистрироваться", variant="primary")
                reg_cancel_btn = gr.Button("Отмена")
            reg_message = gr.Markdown("")
        
        # Основные вкладки
        with gr.Tabs():
            # Вкладка "Говорить"
            with gr.TabItem("🎤 Говорить"):
                speak_text = gr.Markdown("### Прочитайте текст:")
                current_text = gr.Markdown("Нажмите 'Получить текст' для начала")
                
                with gr.Row():
                    get_text_btn = gr.Button("Получить текст для записи", variant="primary")
                
                gr.Markdown("### Запись аудио:")
                gr.Markdown("*Нажмите кнопку записи ниже, разрешите доступ к микрофону, прочитайте текст и остановите запись*")
                
                with gr.Row():
                    audio_input = gr.Audio(
                        sources=["microphone"], 
                        type="numpy", 
                        label="🎤 Запись с микрофона",
                        show_label=True,
                        interactive=True,
                        format="wav"
                    )
                
                with gr.Row():
                    save_audio_btn = gr.Button("💾 Сохранить запись", variant="primary", size="lg")
                    
                speak_message = gr.Markdown("")
            
            # Вкладка "Послушать"
            with gr.TabItem("👂 Послушать"):
                listen_text = gr.Markdown("### Текст:")
                current_listen_text = gr.Markdown("Нажмите '🔄 Загрузить аудио' для начала прослушивания")
                
                gr.Markdown("### Прослушивание:")
                audio_player = gr.Audio(
                    label="🔊 Аудиозапись", 
                    interactive=False,
                    show_label=True,
                    container=True
                )
                
                audio_info = gr.Markdown("Информация об аудио")
                
                with gr.Row():
                    load_audio_btn = gr.Button("🔄 Загрузить аудио", variant="primary")
                
                with gr.Row():
                    prev_audio_btn = gr.Button("⬅️ Предыдущее")
                    thumbs_up_btn = gr.Button("👍 Нравится")
                    thumbs_down_btn = gr.Button("👎 Не нравится")
                    next_audio_btn = gr.Button("Следующее ➡️")
                

                
                listen_message = gr.Markdown("")
                vote_stats = gr.Markdown("👍 0 | 👎 0")
            
            # Вкладка "Записать"
            with gr.TabItem("✍️ Записать"):
                gr.Markdown("### Добавить новый текст")
                new_text_input = gr.Textbox(
                    label="Текст для записи",
                    placeholder="Введите текст, который будут читать другие пользователи...",
                    lines=3
                )
                
                add_text_btn = gr.Button("💾 Добавить текст", variant="primary")
                add_text_message = gr.Markdown("")
        
        # Обработчики событий
        
        # Авторизация
        login_btn.click(
            app.login,
            inputs=[login_email, login_password],
            outputs=[login_message, user_state, login_panel, user_panel]
        ).then(
            lambda user: f"### {user}" if user else "",
            inputs=[user_state],
            outputs=[user_name_display]
        )
        
        logout_btn.click(
            app.logout,
            outputs=[login_message, user_state, login_panel, user_panel]
        ).then(
            lambda: ("", ""),
            outputs=[login_email, login_password]
        )
        
        # Регистрация
        register_btn.click(
            lambda: gr.update(visible=True),
            outputs=[register_panel]
        )
        
        reg_cancel_btn.click(
            lambda: (gr.update(visible=False), "", "", "", ""),
            outputs=[register_panel, reg_email, reg_password, reg_name, reg_message]
        )
        
        reg_submit_btn.click(
            app.register,
            inputs=[reg_email, reg_password, reg_name],
            outputs=[reg_message]
        ).then(
            lambda: (gr.update(visible=False), "", "", ""),
            outputs=[register_panel, reg_email, reg_password, reg_name]
        )
        
        # Говорить
        get_text_btn.click(
            app.get_text_for_speaking,
            outputs=[current_text, gr.State()]
        )
        
        save_audio_btn.click(
            app.save_recording,
            inputs=[audio_input],
            outputs=[speak_message, current_text, audio_input]
        )
        
        # Послушать
        load_audio_btn.click(
            app.get_audio_for_listening,
            outputs=[current_listen_text, audio_player, audio_info, gr.State(), gr.State(), current_audio_id, current_user_vote]
        ).then(
            update_button_styles,
            inputs=[gr.State(), gr.State(), current_user_vote],
            outputs=[vote_stats, thumbs_up_btn, thumbs_down_btn]
        )
        
        next_audio_btn.click(
            lambda: app.get_audio_for_listening("next"),
            outputs=[current_listen_text, audio_player, audio_info, gr.State(), gr.State(), current_audio_id, current_user_vote]
        ).then(
            update_button_styles,
            inputs=[gr.State(), gr.State(), current_user_vote],
            outputs=[vote_stats, thumbs_up_btn, thumbs_down_btn]
        )
        
        prev_audio_btn.click(
            lambda: app.get_audio_for_listening("prev"),
            outputs=[current_listen_text, audio_player, audio_info, gr.State(), gr.State(), current_audio_id, current_user_vote]
        ).then(
            update_button_styles,
            inputs=[gr.State(), gr.State(), current_user_vote],
            outputs=[vote_stats, thumbs_up_btn, thumbs_down_btn]
        )
        
        thumbs_up_btn.click(
            lambda audio_id: app.vote_and_next("up", audio_id),
            inputs=[current_audio_id],
            outputs=[listen_message, current_listen_text, audio_player, audio_info, gr.State(), gr.State(), current_audio_id, current_user_vote]
        ).then(
            update_button_styles,
            inputs=[gr.State(), gr.State(), current_user_vote],
            outputs=[vote_stats, thumbs_up_btn, thumbs_down_btn]
        )
        
        thumbs_down_btn.click(
            lambda audio_id: app.vote_and_next("down", audio_id),
            inputs=[current_audio_id],
            outputs=[listen_message, current_listen_text, audio_player, audio_info, gr.State(), gr.State(), current_audio_id, current_user_vote]
        ).then(
            update_button_styles,
            inputs=[gr.State(), gr.State(), current_user_vote],
            outputs=[vote_stats, thumbs_up_btn, thumbs_down_btn]
        )
        
        # Записать
        add_text_btn.click(
            app.add_new_text,
            inputs=[new_text_input],
            outputs=[add_text_message, new_text_input]
        )
    
    return interface

if __name__ == "__main__":
    interface = create_interface()
    interface.launch(server_name="0.0.0.0", server_port=8081, share=False)
