# Ảnh xem trước Facebook tự cập nhật cho tongkhopages

Nhánh `preview-images` trong repo GitHub công khai lưu các ảnh PNG mà Facebook đọc khi chia sẻ link. Workflow đọc dữ liệu Fanpage từ Apps Script hiện có và tạo PNG 1200 × 630 từ 10 Page đầu. Nó chỉ đổi ảnh khi nội dung xem trước thay đổi. Cloudflare nhận duy nhất `dist/index.html`. Hai iframe và URL Worker giữ nguyên.

Trong GitHub, lưu `CLOUDFLARE_ACCOUNT_ID` và `CLOUDFLARE_API_TOKEN` vào **Settings → Secrets and variables → Actions**. Tạo account API token với phạm vi **Specified Workers**, chọn riêng `tongkhopages` và quyền **Individual Workers Editor**. Bấm **Actions → Cập nhật ảnh Facebook → Run workflow** lần đầu để xác nhận hoạt động. Lịch sau đó chạy ở phút 17 và 47 mỗi giờ. URL ảnh chứa mã băm PNG mới, hỗ trợ Meta nhận diện bản ảnh mới. Dùng [Sharing Debugger](https://developers.facebook.com/tools/debug/) khi Facebook vẫn giữ preview cũ.

[Cloudflare và GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/) · [Meta Open Graph](https://developers.facebook.com/docs/sharing/webmasters/)
