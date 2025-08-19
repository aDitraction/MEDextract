from doctr.models import ocr_predictor
from doctr.io import DocumentFile


# detection = "db_resnet50"
# recocg = "master"

predictor = ocr_predictor(det_arch="db_resnet50", reco_arch="sar_resnet31", pretrained=True)

def extract_text_from_image(image_path: str) -> str:
	"""
	Run OCR on the given image and return the rendered string result.

	Parameters
	----------
	image_path: str
		Path to the image file to process.

	Returns
	-------
	str
		The text content extracted from the image.
	"""
	local_doc = DocumentFile.from_images(image_path)
	local_result = predictor(local_doc)
	return local_result.render()

if __name__ == "__main__":
	img_path = "img/03.jpeg"
	print(extract_text_from_image(img_path))
