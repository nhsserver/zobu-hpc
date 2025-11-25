"""
ZOBU - SSH Bağlantı Yöneticisi
"""
import paramiko
import io
import logging
from typing import Optional, Tuple, Dict
from pathlib import Path

logger = logging.getLogger(__name__)


class SSHManager:
    """SSH bağlantı ve komut çalıştırma yöneticisi"""

    def __init__(self):
        self.client = None

    def connect(
        self,
        host: str,
        username: str,
        password: Optional[str] = None,
        key_path: Optional[str] = None,
        key_content: Optional[str] = None,
        port: int = 22,
        timeout: int = 10
    ) -> bool:
        """
        SSH bağlantısı kur

        Args:
            host: Hedef sunucu IP/hostname
            username: SSH kullanıcı adı
            password: Şifre (opsiyonel)
            key_path: SSH key dosya yolu (opsiyonel)
            key_content: SSH key içeriği (opsiyonel)
            port: SSH portu
            timeout: Bağlantı timeout süresi

        Returns:
            bool: Bağlantı başarılı mı?
        """
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # SSH key kullan
            pkey = None
            if key_content:
                # Key içeriğinden RSA key oluştur
                try:
                    key_file = io.StringIO(key_content)
                    pkey = paramiko.RSAKey.from_private_key(key_file)
                except Exception:
                    # RSA değilse DSS dene
                    try:
                        key_file = io.StringIO(key_content)
                        pkey = paramiko.DSSKey.from_private_key(key_file)
                    except Exception:
                        # ED25519 dene
                        try:
                            key_file = io.StringIO(key_content)
                            pkey = paramiko.Ed25519Key.from_private_key(key_file)
                        except Exception as e:
                            logger.warning(f"Key içeriği parse edilemedi: {e}")

            elif key_path and Path(key_path).exists():
                # Key dosyasından oku
                try:
                    pkey = paramiko.RSAKey.from_private_key_file(key_path)
                except Exception:
                    try:
                        pkey = paramiko.DSSKey.from_private_key_file(key_path)
                    except Exception:
                        try:
                            pkey = paramiko.Ed25519Key.from_private_key_file(key_path)
                        except Exception as e:
                            logger.warning(f"Key dosyası okunamadı: {e}")

            # Bağlan
            self.client.connect(
                hostname=host,
                port=port,
                username=username,
                password=password,
                pkey=pkey,
                timeout=timeout,
                look_for_keys=False,
                allow_agent=False
            )

            logger.info(f"SSH bağlantısı başarılı: {username}@{host}:{port}")
            return True

        except paramiko.AuthenticationException:
            logger.error(f"SSH authentication hatası: {username}@{host}")
            return False
        except paramiko.SSHException as e:
            logger.error(f"SSH hatası: {e}")
            return False
        except Exception as e:
            logger.error(f"Bağlantı hatası: {e}")
            return False

    def execute_command(self, command: str, timeout: int = 30) -> Tuple[int, str, str]:
        """
        SSH üzerinden komut çalıştır

        Args:
            command: Çalıştırılacak komut
            timeout: Komut timeout süresi

        Returns:
            Tuple[exit_code, stdout, stderr]
        """
        if not self.client:
            return -1, "", "SSH bağlantısı yok"

        try:
            stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
            exit_code = stdout.channel.recv_exit_status()

            stdout_str = stdout.read().decode('utf-8', errors='ignore')
            stderr_str = stderr.read().decode('utf-8', errors='ignore')

            return exit_code, stdout_str, stderr_str

        except paramiko.SSHException as e:
            logger.error(f"Komut çalıştırma hatası: {e}")
            return -1, "", str(e)
        except Exception as e:
            logger.error(f"Beklenmeyen hata: {e}")
            return -1, "", str(e)

    def test_connection(self) -> bool:
        """Bağlantıyı test et"""
        if not self.client:
            return False

        try:
            exit_code, stdout, stderr = self.execute_command("echo 'test'", timeout=5)
            return exit_code == 0 and "test" in stdout
        except Exception:
            return False

    def disconnect(self):
        """Bağlantıyı kapat"""
        if self.client:
            try:
                self.client.close()
                logger.info("SSH bağlantısı kapatıldı")
            except Exception as e:
                logger.error(f"Bağlantı kapatma hatası: {e}")
            finally:
                self.client = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
