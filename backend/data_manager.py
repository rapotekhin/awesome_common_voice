import pandas as pd
import os
import csv
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
import soundfile as sf
import numpy as np


class DataManager:
    """Класс для управления метаданными и аудиофайлами"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.audio_dir = os.path.join(data_dir, "audio")
        self.csv_path = os.path.join(data_dir, "metadata.csv")
        self.users_csv_path = os.path.join(data_dir, "users.csv")
        
        # Создаем необходимые директории
        os.makedirs(self.audio_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        
        # Инициализируем CSV файлы
        self._init_metadata_csv()
        self._init_users_csv()
        
    def _init_metadata_csv(self):
        """Инициализация CSV файла с метаданными"""
        if not os.path.exists(self.csv_path):
            columns = [
                "id", "filepath", "text", "datetime_text_creation",
                "datetime_audio_recording", "owner", "recorder",
                "up_votes", "down_votes", "duration_seconds", "user_votes"
            ]
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, quoting=csv.QUOTE_ALL)
                writer.writerow(columns)
        else:
            # Проверяем, есть ли колонка user_votes, если нет - добавляем
            df = pd.read_csv(self.csv_path)
            if 'user_votes' not in df.columns:
                df['user_votes'] = ""
                df.to_csv(self.csv_path, index=False, quoting=csv.QUOTE_ALL)
    
    def _init_users_csv(self):
        """Инициализация CSV файла с пользователями"""
        if not os.path.exists(self.users_csv_path):
            columns = ["email", "password", "name"]
            with open(self.users_csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, quoting=csv.QUOTE_ALL)
                writer.writerow(columns)
    
    def get_next_id(self) -> int:
        """Получить следующий ID для новой записи"""
        try:
            df = pd.read_csv(self.csv_path)
            if len(df) == 0:
                return 1
            return df['id'].max() + 1
        except:
            return 1
    
    def add_text(self, text: str, owner: str) -> int:
        """Добавить новый текст в базу данных"""
        record_id = self.get_next_id()
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        new_row = [
            record_id, "", text, current_time, "", owner, "", 0, 0, "", ""
        ]
        
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, quoting=csv.QUOTE_ALL)
            writer.writerow(new_row)
            
        return record_id
    
    def save_audio(self, record_id: int, audio_data: np.ndarray, sample_rate: int, recorder: str) -> str:
        """Сохранить аудиофайл и обновить метаданные"""
        filename = f"{record_id}.wav"
        filepath = os.path.join(self.audio_dir, filename)
        
        # Сохраняем аудио
        sf.write(filepath, audio_data, sample_rate)
        
        # Вычисляем длительность
        duration = len(audio_data) / sample_rate
        
        # Обновляем CSV
        df = pd.read_csv(self.csv_path)
        mask = df['id'] == record_id
        df.loc[mask, 'filepath'] = f"audio/{filename}"
        df.loc[mask, 'datetime_audio_recording'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        df.loc[mask, 'recorder'] = recorder
        df.loc[mask, 'duration_seconds'] = duration
        
        df.to_csv(self.csv_path, index=False, quoting=csv.QUOTE_ALL)
        
        return filepath
    
    def get_text_for_recording(self, user: str) -> Optional[Dict[str, Any]]:
        """Получить текст для записи (без аудио)"""
        try:
            df = pd.read_csv(self.csv_path)
            # Ищем записи без аудио, которые пользователь не создавал
            available = df[(df['datetime_audio_recording'].isna() | (df['datetime_audio_recording'] == '')) & 
                          (df['owner'] != user)]
            
            if len(available) == 0:
                return None
                
            record = available.iloc[0]
            return {
                'id': record['id'],
                'text': record['text'],
                'owner': record['owner']
            }
        except:
            return None
    
    def get_audio_for_listening(self, user: str, index: int = 0) -> Optional[Dict[str, Any]]:
        """Получить аудио для прослушивания"""
        try:
            df = pd.read_csv(self.csv_path)
            # Ищем записи с аудио, которые пользователь не записывал
            available = df[(df['datetime_audio_recording'].notna()) & 
                          (df['datetime_audio_recording'] != '') &
                          (df['recorder'] != user)]
            
            if len(available) == 0 or index >= len(available):
                return None
                
            record = available.iloc[index]
            
            # Проверяем, голосовал ли пользователь
            user_votes = record.get('user_votes', '')
            user_vote = None
            if user_votes and not pd.isna(user_votes) and str(user_votes).strip():
                try:
                    # Парсим JSON список: [{"email": "user@example.com", "vote": "up"}, ...]
                    votes_list = json.loads(str(user_votes))
                    for vote_entry in votes_list:
                        if isinstance(vote_entry, dict) and vote_entry.get('email') == user:
                            user_vote = vote_entry.get('vote')
                            break
                except (json.JSONDecodeError, TypeError):
                    # Если не удалось парсить JSON, значит старый формат или пустое значение
                    pass
            
            return {
                'id': record['id'],
                'text': record['text'],
                'filepath': os.path.join(self.data_dir, record['filepath']),
                'up_votes': record['up_votes'],
                'down_votes': record['down_votes'],
                'user_vote': user_vote,
                'index': index,
                'total': len(available)
            }
        except Exception as e:
            print(f"Error in get_audio_for_listening: {e}")
            return None
    
    def vote_audio(self, record_id: int, vote_type: str, user_email: str):
        """Поставить оценку аудио (up или down) от конкретного пользователя (по email)"""
        try:
            df = pd.read_csv(self.csv_path)
            mask = df['id'] == record_id
            
            if not any(mask):
                return False
            
            # Получаем текущие голоса пользователей
            current_user_votes = df.loc[mask, 'user_votes'].iloc[0]
            votes_list = []
            
            # Парсим существующие голоса
            if current_user_votes and not pd.isna(current_user_votes) and str(current_user_votes).strip():
                try:
                    votes_list = json.loads(str(current_user_votes))
                    if not isinstance(votes_list, list):
                        votes_list = []
                except (json.JSONDecodeError, TypeError):
                    votes_list = []
            
            # Ищем предыдущий голос пользователя
            previous_vote = None
            user_vote_index = -1
            for i, vote_entry in enumerate(votes_list):
                if isinstance(vote_entry, dict) and vote_entry.get('email') == user_email:
                    previous_vote = vote_entry.get('vote')
                    user_vote_index = i
                    break
            
            # Обновляем счетчики
            current_up = int(df.loc[mask, 'up_votes'].iloc[0])
            current_down = int(df.loc[mask, 'down_votes'].iloc[0])
            
            # Убираем предыдущий голос если был
            if previous_vote == 'up':
                current_up = max(0, current_up - 1)
            elif previous_vote == 'down':
                current_down = max(0, current_down - 1)
            
            # Добавляем новый голос
            if vote_type == 'up':
                current_up += 1
            elif vote_type == 'down':
                current_down += 1
            
            # Обновляем или добавляем голос пользователя
            new_vote_entry = {"email": user_email, "vote": vote_type}
            if user_vote_index >= 0:
                votes_list[user_vote_index] = new_vote_entry
            else:
                votes_list.append(new_vote_entry)
            
            # Формируем новую строку user_votes в JSON формате
            new_user_votes = json.dumps(votes_list)
            
            # Сохраняем изменения
            df.loc[mask, 'up_votes'] = current_up
            df.loc[mask, 'down_votes'] = current_down
            df.loc[mask, 'user_votes'] = new_user_votes
            
            df.to_csv(self.csv_path, index=False, quoting=csv.QUOTE_ALL)
            return True
        except Exception as e:
            print(f"Error in vote_audio: {e}")
            return False
    
    def register_user(self, email: str, password: str, name: str) -> bool:
        """Регистрация нового пользователя"""
        try:
            # Проверяем, существует ли пользователь
            if self.get_user(email):
                return False
                
            with open(self.users_csv_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, quoting=csv.QUOTE_ALL)
                writer.writerow([email, password, name])
            return True
        except:
            return False
    
    def get_user(self, email: str) -> Optional[Dict[str, str]]:
        """Получить данные пользователя"""
        try:
            df = pd.read_csv(self.users_csv_path)
            user_row = df[df['email'] == email]
            if len(user_row) > 0:
                user = user_row.iloc[0]
                return {
                    'email': user['email'],
                    'password': user['password'],
                    'name': user['name']
                }
            return None
        except:
            return None
    
    def login_user(self, email: str, password: str) -> Optional[str]:
        """Аутентификация пользователя"""
        user = self.get_user(email)
        if user and user['password'] == password:
            return user['name']
        return None
    
    def get_stats(self) -> Dict[str, int]:
        """Получить статистику"""
        try:
            df = pd.read_csv(self.csv_path)
            return {
                'total_texts': len(df),
                'recorded_audio': len(df[df['datetime_audio_recording'].notna() & 
                                    (df['datetime_audio_recording'] != '')]),
                'total_votes': df['up_votes'].sum() + df['down_votes'].sum()
            }
        except:
            return {'total_texts': 0, 'recorded_audio': 0, 'total_votes': 0}
