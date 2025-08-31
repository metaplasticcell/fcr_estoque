from controllers.product_controller import ProductController
from models.database import Database
from models.product_model import ProductModel
from reports.report_generator import ReportGenerator
from views.main_view import MainView

def main():
    db = Database()
    model = ProductModel(db)
    report = ReportGenerator()
    controller = ProductController(model, report)
    app = MainView(controller)
    controller.set_view(app)
    app.run()

if __name__ == "__main__":
    main()
