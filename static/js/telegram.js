// ====== CẤU HÌNH TELEGRAM ======
const TELEGRAM_BOT_TOKEN = "8379027661:AAEhccLXcDD9cultBNodlHFZ8GB7HH6ieZA"; 
const TELEGRAM_CHAT_ID = "-5258846619";

let notifiedOrderIds = new Set(JSON.parse(localStorage.getItem('notifiedOrders') || '[]'));
let isFirstLoadForTele = notifiedOrderIds.size === 0;

function sendTelegramNotification(msg) {
    if (!TELEGRAM_BOT_TOKEN || TELEGRAM_BOT_TOKEN.includes('ĐIỀN') || !TELEGRAM_CHAT_ID) return;
    const url = `https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`;
    fetch(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ chat_id: TELEGRAM_CHAT_ID, text: msg, parse_mode: 'HTML' })
    }).catch(err => console.error("Lỗi gửi Tele:", err));
}

function checkAndNotifyNewOrders(orders) {
    let hasNew = false;
    orders.forEach(po => {
        const oid = String(po.id);
        if (!notifiedOrderIds.has(oid)) {
            notifiedOrderIds.add(oid);
            hasNew = true;
            
            // Không báo các đơn cũ từ trước khi mở tab
            if (!isFirstLoadForTele) {
                const sideStr = String(po.side) === '0' ? '🟢 ĐƠN MUA' : '🔴 ĐƠN BÁN';
                const amount = parseFloat(po.amount || 0).toLocaleString();
                const qty = parseFloat(po.quantity || po.current_usdt || 0).toFixed(2);
                const msg = `🚨 <b>CÓ ${sideStr} MỚI!</b>\n\n` +
                            `🆔 ID: <code>${po.id}</code>\n` +
                            `👤 Nick: <b>${po.account_name}</b>\n` +
                            `💵 Giá trị: <b>${amount} ${po.currencyId || '?'}</b> (~ ${qty} USDT)\n` +
                            `💳 PTTT: <b>${po.payment_method_name}</b>\n` +
                            `⏳ Lúc: ${new Date().toLocaleTimeString('vi-VN')}`;
                sendTelegramNotification(msg);
            }
        }
    });

    if (hasNew) {
        // Giữ lại 500 ID gần nhất để tránh nặng bộ nhớ trình duyệt
        let arr = [...notifiedOrderIds];
        if (arr.length > 500) arr = arr.slice(arr.length - 500);
        notifiedOrderIds = new Set(arr);
        localStorage.setItem('notifiedOrders', JSON.stringify([...notifiedOrderIds]));
    }
    isFirstLoadForTele = false;
}