import pickle

class ClassifierLoader:
   
    
    _instance = None
    _model = None
    _tfidf = None
    _loaded = False

    def __new__(cls):
        # ensure only one instance exists
        if cls._instance is None:
            cls._instance = super(ClassifierLoader, cls).__new__(cls)
        return cls._instance

    def load_models(self):
        """Load model + TF-IDF only once"""
        if not self._loaded:
            print("Loading ML model and TF-IDF vectorizer...")

            with open("ml/model.pkl", "rb") as f:
                self._model = pickle.load(f)

            with open("ml/tfidf.pkl", "rb") as f:
                self._tfidf = pickle.load(f)

            self._loaded = True
        return self._model, self._tfidf

    def get_models(self):
        """Safe getter for loaded model + tfidf"""
        return self._model, self._tfidf


# Create one global instance
classifier_loader = ClassifierLoader()
classifier_loader.load_models()
