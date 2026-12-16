Рефакторинг:
Изенение 1:
Заменяем log=[] на log=None
Тесты до изменения:
collected 10 items

refactoring-workshop/test_checkout.py::test_empty_order_returns_none PASSED                  [ 10%]
refactoring-workshop/test_checkout.py::test_simple_regular_order_ru PASSED                   [ 20%]
refactoring-workshop/test_checkout.py::test_vip_gets_five_percent_and_half_shipping PASSED   [ 30%]
refactoring-workshop/test_checkout.py::test_loyal_regular_customer_gets_three_percent PASSED [ 40%]
refactoring-workshop/test_checkout.py::test_kazakhstan_tax_and_shipping PASSED               [ 50%]
refactoring-workshop/test_checkout.py::test_freeship_promo_removes_shipping PASSED           [ 60%]
refactoring-workshop/test_checkout.py::test_bulk_discount_from_ten_items PASSED              [ 70%]
refactoring-workshop/test_checkout.py::test_negative_price_is_rejected PASSED                [ 80%]
refactoring-workshop/test_checkout.py::test_custom_log PASSED                                [ 90%]
refactoring-workshop/test_checkout.py::test_checkout_without_log PASSED                      [100%]

======================================= 10 passed in 0.05s ========================================



тесты после изменения:

collected 10 items

test_checkout.py::test_empty_order_returns_none PASSED                                       [ 10%]
test_checkout.py::test_simple_regular_order_ru PASSED                                        [ 20%]
test_checkout.py::test_vip_gets_five_percent_and_half_shipping PASSED                        [ 30%]
test_checkout.py::test_loyal_regular_customer_gets_three_percent PASSED                      [ 40%]
test_checkout.py::test_kazakhstan_tax_and_shipping PASSED                                    [ 50%]
test_checkout.py::test_freeship_promo_removes_shipping PASSED                                [ 60%]
test_checkout.py::test_bulk_discount_from_ten_items PASSED                                   [ 70%]
test_checkout.py::test_negative_price_is_rejected PASSED                                     [ 80%]
test_checkout.py::test_custom_log PASSED                                                     [ 90%]
test_checkout.py::test_checkout_without_log PASSED                                           [100%]

======================================= 10 passed in 0.04s ========================================

Удаляем ненужные импорты
Тесты после удаления:
collected 10 items

test_checkout.py::test_empty_order_returns_none PASSED                                       [ 10%]
test_checkout.py::test_simple_regular_order_ru PASSED                                        [ 20%]
test_checkout.py::test_vip_gets_five_percent_and_half_shipping PASSED                        [ 30%]
test_checkout.py::test_loyal_regular_customer_gets_three_percent PASSED                      [ 40%]
test_checkout.py::test_kazakhstan_tax_and_shipping PASSED                                    [ 50%]
test_checkout.py::test_freeship_promo_removes_shipping PASSED                                [ 60%]
test_checkout.py::test_bulk_discount_from_ten_items PASSED                                   [ 70%]
test_checkout.py::test_negative_price_is_rejected PASSED                                     [ 80%]
test_checkout.py::test_custom_log PASSED                                                     [ 90%]
test_checkout.py::test_checkout_without_log PASSED                                           [100%]

======================================= 10 passed in 0.04s ========================================


Удаление глобальных переменных
Тесты после изменения:
collected 10 items

test_checkout.py::test_empty_order_returns_none PASSED                                       [ 10%]
test_checkout.py::test_simple_regular_order_ru PASSED                                        [ 20%]
test_checkout.py::test_vip_gets_five_percent_and_half_shipping PASSED                        [ 30%]
test_checkout.py::test_loyal_regular_customer_gets_three_percent PASSED                      [ 40%]
test_checkout.py::test_kazakhstan_tax_and_shipping PASSED                                    [ 50%]
test_checkout.py::test_freeship_promo_removes_shipping PASSED                                [ 60%]
test_checkout.py::test_bulk_discount_from_ten_items PASSED                                   [ 70%]
test_checkout.py::test_negative_price_is_rejected PASSED                                     [ 80%]
test_checkout.py::test_custom_log PASSED                                                     [ 90%]
test_checkout.py::test_checkout_without_log PASSED                                           [100%]

======================================= 10 passed in 0.04s ========================================

3 разюивка функции
collected 10 items

test_checkout.py::test_empty_order_returns_none PASSED                                       [ 10%]
test_checkout.py::test_simple_regular_order_ru PASSED                                        [ 20%]
test_checkout.py::test_vip_gets_five_percent_and_half_shipping PASSED                        [ 30%]
test_checkout.py::test_loyal_regular_customer_gets_three_percent PASSED                      [ 40%]
test_checkout.py::test_kazakhstan_tax_and_shipping PASSED                                    [ 50%]
test_checkout.py::test_freeship_promo_removes_shipping PASSED                                [ 60%]
test_checkout.py::test_bulk_discount_from_ten_items PASSED                                   [ 70%]
test_checkout.py::test_negative_price_is_rejected PASSED                                     [ 80%]
test_checkout.py::test_custom_log PASSED                                                     [ 90%]
test_checkout.py::test_checkout_without_log PASSED                                           [100%]

======================================= 10 passed in 0.05s ========================================
