"""
Módulo para ler e extrair dados de arquivos PDF de Atestado de Saúde Ocupacional (ASO)
"""

import pdfplumber
import re
from datetime import datetime
from dateutil import parser as date_parser
from typing import Optional, Dict, Any


class PDFReader:
    """Classe para leitura e extração de dados de documentos PDF ASO"""
    
    def __init__(self, filepath: str):
        """
        Inicializa o leitor de PDF
        
        Args:
            filepath: Caminho do arquivo PDF
        """
        self.filepath = filepath
        self.text = None
        self.raw_text = None
        
    def extract_text(self) -> str:
        """
        Extrai todo o texto do PDF
        
        Returns:
            String contendo todo o texto do PDF
        """
        try:
            with pdfplumber.open(self.filepath) as pdf:
                self.raw_text = ""
                for page in pdf.pages:
                    self.raw_text += page.extract_text() + "\n"
                self.text = self.raw_text.lower()
                return self.raw_text
        except Exception as e:
            raise Exception(f"Erro ao extrair texto do PDF: {str(e)}")
    
    def extract_employee_name(self) -> Optional[str]:
        """
        Extrai o nome do funcionário do PDF
        
        Returns:
            Nome do funcionário ou None se não encontrado
        """
        if not self.text:
            self.extract_text()
        
        # Padrões comuns em ASO
        patterns = [
            r"(?:nome|paciente|funcionário|trabalhador|segurado)[\s:]*\n?\s*([A-ZÁÉÍÓÚ][a-záéíóúâãõç\s]+)(?:\n|$)",
            r"^([A-ZÁÉÍÓÚ][a-záéíóúâãõç\s]+)$",
            r"(?:nome|paciente)[\s:]*\n?\s*([A-ZÁÉÍÓÚ][a-záéíóúâãõç\s]+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, self.raw_text, re.MULTILINE | re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Filtra nomes muito curtos ou que parecem ser lixo
                if len(name) > 3 and name.count(' ') >= 1:
                    return name.title()
        
        return None
    
    def extract_exam_date(self) -> Optional[str]:
        """
        Extrai a data do exame do PDF
        Retorna no formato: "DD MM AAAA"
        
        Returns:
            Data do exame formatada ou None se não encontrada
        """
        if not self.text:
            self.extract_text()
        
        # Padrões para datas
        date_patterns = [
            r"(?:data|exame|realizado)[\s:]*\n?\s*(\d{1,2})\s*[/-]\s*(\d{1,2})\s*[/-]\s*(\d{4})",
            r"(\d{1,2})\s*[/-]\s*(\d{1,2})\s*[/-]\s*(\d{4})",
            r"(?:em\s+)?(\d{1,2})\s+de\s+(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro|[a-z]+)\s+de\s+(\d{4})",
        ]
        
        months = {
            'janeiro': 1, 'fevereiro': 2, 'março': 3, 'abril': 4,
            'maio': 5, 'junho': 6, 'julho': 7, 'agosto': 8,
            'setembro': 9, 'outubro': 10, 'novembro': 11, 'dezembro': 12
        }
        
        for pattern in date_patterns:
            matches = re.finditer(pattern, self.raw_text, re.IGNORECASE)
            for match in matches:
                groups = match.groups()
                if len(groups) >= 3:
                    try:
                        day = int(groups[0])
                        month = int(groups[1])
                        year = int(groups[2])
                        
                        # Valida data
                        date_obj = datetime(year, month, day)
                        return f"{day:02d} {month:02d} {year}"
                    except (ValueError, TypeError):
                        continue
        
        return None
    
    def extract_category(self) -> Optional[str]:
        """
        Extrai a categoria/tipo de atendimento do PDF
        
        Returns:
            Categoria do atendimento ou None se não encontrada
        """
        if not self.text:
            self.extract_text()
        
        # Categorias comuns em ASO
        categories = [
            ('admissional', 'ADMISSIONAL'),
            ('periódico', 'PERIÓDICO'),
            ('demissional', 'DEMISSIONAL'),
            ('retorno', 'RETORNO'),
            ('mudança de função', 'MUDANÇA DE FUNÇÃO'),
            ('ocupacional', 'OCUPACIONAL'),
        ]
        
        for pattern, label in categories:
            if re.search(rf"\b{pattern}\b", self.text, re.IGNORECASE):
                return label
        
        return None
    
    def extract_aso_data(self) -> Dict[str, Optional[str]]:
        """
        Extrai todos os dados necessários do ASO
        
        Returns:
            Dicionário com os dados extraídos: nome, data_exame, categoria
        """
        self.extract_text()
        
        return {
            'nome': self.extract_employee_name(),
            'data_exame': self.extract_exam_date(),
            'categoria': self.extract_category(),
        }
    
    def print_extracted_data(self) -> None:
        """Imprime os dados extraídos no console"""
        data = self.extract_aso_data()
        print("\n" + "="*60)
        print("DADOS EXTRAÍDOS DO ASO")
        print("="*60)
        print(f"Nome do Funcionário: {data['nome'] or 'NÃO ENCONTRADO'}")
        print(f"Data do Exame: {data['data_exame'] or 'NÃO ENCONTRADA'}")
        print(f"Categoria/Tipo: {data['categoria'] or 'NÃO ENCONTRADA'}")
        print("="*60 + "\n")
