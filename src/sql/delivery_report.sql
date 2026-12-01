DROP PROCEDURE IF EXISTS public.get_delivery_report(INT);

CREATE OR REPLACE PROCEDURE public.get_delivery_report(target_shop_id INT)
LANGUAGE plpgsql
AS $$
DECLARE
    report_cursor REFCURSOR := 'delivery_report';
BEGIN
    OPEN report_cursor FOR
        SELECT COUNT(*) AS delivery_count
            , COALESCE(SUM(d.total_cost), 0) AS total_cost
        FROM public.deliveries AS d
        WHERE d.shop_id = target_shop_id;
END;
$$;
