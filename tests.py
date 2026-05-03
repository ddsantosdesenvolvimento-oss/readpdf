"""
Testes unitários para os módulos pdf_reader e file_renamer
"""

import unittest
import os
import tempfile
from unittest.mock import patch, MagicMock

from pdf_reader import PDFReader
from file_renamer import FileRenamer


class TestFileRenamer(unittest.TestCase):
    """Testes para a classe FileRenamer"""
    
    def test_sanitize_name_removes_invalid_chars(self):
        """Testa remoção de caracteres inválidos"""
        test_cases = [
            ('João Silva', 'João Silva'),
            ('João: Silva', 'João Silva'),
            ('João"Silva', 'JoãoSilva'),
            ('João/Silva', 'JoãoSilva'),
            ('João*Silva', 'JoãoSilva'),
        ]
        
        for input_name, expected in test_cases:
            result = FileRenamer.sanitize_name(input_name)
            self.assertEqual(result, expected, 
                           f"Failed for input: {input_name}")
    
    def test_sanitize_name_removes_multiple_spaces(self):
        """Testa remoção de espaços múltiplos"""
        input_name = 'João    Silva    Santos'
        expected = 'João Silva Santos'
        result = FileRenamer.sanitize_name(input_name)
        self.assertEqual(result, expected)
    
    def test_build_new_name_format(self):
        """Testa construção do nome no formato correto"""
        nome = 'João Silva'
        categoria = 'ADMISSIONAL'
        data = '15 05 2026'
        
        result = FileRenamer.build_new_name(nome, categoria, data)
        expected = 'João Silva - ASO ADMISSIONAL - 15 05 2026.pdf'
        
        self.assertEqual(result, expected)
    
    def test_build_new_name_with_special_chars(self):
        """Testa construção do nome com caracteres especiais"""
        nome = 'João"Silva'
        categoria = 'PERIÓDICO'
        data = '20 03 2026'
        
        result = FileRenamer.build_new_name(nome, categoria, data)
        # Não deve conter caracteres inválidos
        self.assertNotIn('"', result)
        self.assertTrue(result.endswith('.pdf'))
    
    def test_preview_new_name(self):
        """Testa preview do novo nome"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            renamer = FileRenamer(tmp_path)
            preview = renamer.preview_new_name('José Santos', 'DEMISSIONAL', '10 01 2026')
            
            self.assertIn('José Santos', preview)
            self.assertIn('DEMISSIONAL', preview)
            self.assertIn('10 01 2026', preview)
            self.assertTrue(preview.endswith('.pdf'))
        finally:
            os.unlink(tmp_path)
    
    def test_rename_file_missing_data(self):
        """Testa renomeação com dados faltando"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            renamer = FileRenamer(tmp_path)
            
            # Teste com nome faltando
            success, message = renamer.rename_file('', 'ADMISSIONAL', '15 05 2026')
            self.assertFalse(success)
            self.assertIn('incompletos', message.lower() or 'faltam' in message.lower())
        finally:
            os.unlink(tmp_path)
    
    def test_rename_file_not_found(self):
        """Testa renomeação com arquivo não encontrado"""
        renamer = FileRenamer('/caminho/inexistente/arquivo.pdf')
        success, message = renamer.rename_file('João', 'ADMISSIONAL', '15 05 2026')
        
        self.assertFalse(success)
        self.assertIn('não encontrado', message.lower())


class TestPDFReader(unittest.TestCase):
    """Testes para a classe PDFReader"""
    
    @patch('pdfplumber.open')
    def test_extract_text(self, mock_pdfplumber):
        """Testa extração de texto do PDF"""
        # Mock do PDF
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Texto do PDF"
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page]
        mock_pdfplumber.return_value.__enter__.return_value = mock_pdf
        
        reader = PDFReader('dummy.pdf')
        text = reader.extract_text()
        
        self.assertIsNotNone(text)
        self.assertIn('Texto do PDF', text)
    
    @patch.object(PDFReader, 'extract_text')
    def test_extract_exam_date_valid_format(self, mock_extract):
        """Testa extração de data válida"""
        mock_extract.return_value = "Data do Exame: 15/05/2026"
        
        reader = PDFReader('dummy.pdf')
        reader.text = "data do exame: 15/05/2026"
        reader.raw_text = "Data do Exame: 15/05/2026"
        
        date = reader.extract_exam_date()
        
        # Deve retornar data no formato DD MM AAAA
        self.assertIsNotNone(date)
        if date:
            parts = date.split()
            self.assertEqual(len(parts), 3)  # DD MM AAAA


class TestIntegration(unittest.TestCase):
    """Testes de integração"""
    
    def test_complete_flow(self):
        """Testa fluxo completo: leitura e renomeação"""
        # Cria arquivo temporário
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Testa instanciação das classes
            renamer = FileRenamer(tmp_path)
            new_name = renamer.preview_new_name('Maria Santos', 'ADMISSIONAL', '25 12 2025')
            
            self.assertIn('Maria Santos', new_name)
            self.assertIn('ADMISSIONAL', new_name)
            self.assertIn('25 12 2025', new_name)
        finally:
            os.unlink(tmp_path)


if __name__ == '__main__':
    unittest.main()
