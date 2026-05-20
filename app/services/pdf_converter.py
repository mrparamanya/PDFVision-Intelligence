from pdf2docx import Converter


class DirectPdfConverter:
    def convert_to_docx(self, input_path: str, output_path: str) -> None:
        converter = Converter(input_path)
        try:
            converter.convert(output_path, start=0, end=None)
        finally:
            converter.close()
