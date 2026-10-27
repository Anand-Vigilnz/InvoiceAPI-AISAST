def search_invoices(
    request: Request,
    q: str = Query(min_length=1, max_length=MAX_SEARCH_CHARS),
    user: User = Depends(require_user),
) -> list[Row]:
    sql = "SELECT id, customer_email, amount_cents FROM invoices WHERE org_id = ? AND customer_email LIKE ? ORDER BY id"
    return get_db(request).run_query(sql, (user.org_id, '%' + q + '%'))