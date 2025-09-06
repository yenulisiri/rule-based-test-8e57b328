import unittest
from unittest.mock import patch, MagicMock
from io import StringIO
from main import FinanceTracker, FinanceUI

class TestFinanceTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = FinanceTracker()

    def test_add_income(self):
        self.assertEqual(self.tracker.add_income(100.0, "Salary"), 100.0)
        self.assertEqual(self.tracker.balance, 100.0)
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0], ("Income", 100.0, "Salary"))

    def test_add_expense_sufficient_funds(self):
        self.tracker.add_income(200.0, "Salary")
        self.assertEqual(self.tracker.add_expense(50.0, "Groceries"), 150.0)
        self.assertEqual(self.tracker.balance, 150.0)
        self.assertEqual(len(self.tracker.transactions), 2)
        self.assertEqual(self.tracker.transactions[1], ("Expense", 50.0, "Groceries"))

    def test_add_expense_insufficient_funds(self):
        with self.assertRaises(ValueError) as context:
            self.tracker.add_expense(50.0, "Groceries")
        self.assertEqual(str(context.exception), "Not enough balance for this expense!")

    def test_get_balance(self):
        self.tracker.add_income(150.0, "Freelance")
        self.assertEqual(self.tracker.get_balance(), 150.0)

    def test_get_transactions(self):
        self.tracker.add_income(100.0, "Salary")
        self.tracker.add_expense(25.0, "Dining")
        transactions = self.tracker.get_transactions()
        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[0], ("Income", 100.0, "Salary"))
        self.assertEqual(transactions[1], ("Expense", 25.0, "Dining"))

    def test_clear(self):
        self.tracker.add_income(50.0, "Gift")
        self.tracker.add_expense(10.0, "Coffee")
        self.tracker.clear()
        self.assertEqual(self.tracker.balance, 0.0)
        self.assertEqual(len(self.tracker.transactions), 0)


class TestFinanceUI(unittest.TestCase):
    def setUp(self):
        self.ui = FinanceUI()

    @patch('builtins.input', side_effect=['100', 'Salary'])
    @patch('builtins.print')
    def test_add_income_ui(self, mock_print, mock_input):
        self.ui.add_income()
        self.assertEqual(self.ui.tracker.balance, 100.0)
        self.assertIn("Added income! New balance: 100.00", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['50', 'Groceries'])
    @patch('builtins.print')
    def test_add_expense_ui_sufficient_funds(self, mock_print, mock_input):
        self.ui.tracker.add_income(200.0, "Salary")
        self.ui.add_expense()
        self.assertEqual(self.ui.tracker.balance, 150.0)
        self.assertIn("Added expense! New balance: 150.00", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['50', 'Groceries'])
    @patch('builtins.print')
    def test_add_expense_ui_insufficient_funds(self, mock_print, mock_input):
        self.ui.add_expense()
        self.assertIn("Not enough balance for this expense!", mock_print.call_args_list[-1].args[0])

    @patch('builtins.print')
    def test_show_balance_ui(self, mock_print):
        self.ui.tracker.add_income(75.50, "Part-time Job")
        self.ui.show_balance()
        mock_print.assert_called_with("Your current balance is: 75.50")

    @patch('builtins.print')
    def test_show_transactions_ui(self, mock_print):
        self.ui.tracker.add_income(200.0, "Bonus")
        self.ui.tracker.add_expense(60.0, "Utilities")
        self.ui.show_transactions()

        expected_calls = [
            (("--- Transactions ---",), {}),
            (("Income: 200.00 (Bonus)",), {}),
            (("Expense: 60.00 (Utilities)",), {})
        ]
        actual_calls = [call.args for call in mock_print.call_args_list]

        self.assertEqual(len(actual_calls), 3)
        self.assertEqual(actual_calls[0], expected_calls[0][0])
        self.assertEqual(actual_calls[1], expected_calls[1][0])
        self.assertEqual(actual_calls[2], expected_calls[2][0])

    @patch('builtins.print')
    def test_show_transactions_ui_empty(self, mock_print):
        self.ui.show_transactions()
        mock_print.assert_called_with("No transactions yet.")

    @patch('builtins.input', return_value='invalid')
    @patch('builtins.print')
    def test_get_number_input_invalid(self, mock_print, mock_input):
        with patch('builtins.input', side_effect=['invalid', '50']):
            result = self.ui.get_number_input("Enter a number: ")
            self.assertEqual(result, 50.0)
            self.assertIn("Please enter a valid number!", [call.args[0] for call in mock_print.call_args_list])

    @patch('builtins.input', side_effect=['1', '100', 'Salary', '5'])
    @patch('builtins.print')
    def test_start_add_income_and_exit(self, mock_print, mock_input):
        self.ui.start()
        self.assertIn("Thank you for using Finance Tracker!", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['2', '50', 'Food', '5'])
    @patch('builtins.print')
    def test_start_add_expense_and_exit(self, mock_print, mock_input):
        self.ui.tracker.add_income(100, "Salary")
        self.ui.start()
        self.assertIn("Thank you for using Finance Tracker!", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['3', '5'])
    @patch('builtins.print')
    def test_start_show_balance_and_exit(self, mock_print, mock_input):
        self.ui.tracker.add_income(100, "Salary")
        self.ui.start()
        self.assertIn("Thank you for using Finance Tracker!", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['4', '5'])
    @patch('builtins.print')
    def test_start_show_transactions_and_exit(self, mock_print, mock_input):
        self.ui.tracker.add_income(100, "Salary")
        self.ui.start()
        self.assertIn("Thank you for using Finance Tracker!", mock_print.call_args_list[-1].args[0])

    @patch('builtins.input', side_effect=['6', '5'])
    @patch('builtins.print')
    def test_start_invalid_choice(self, mock_print, mock_input):
        self.ui.start()
        self.assertIn("Invalid choice! Please enter 1-5.", mock_print.call_args_list[-2].args[0])


if __name__ == '__main__':
    unittest.main()