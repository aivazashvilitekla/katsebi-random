FROM public.ecr.aws/nginx/nginx:alpine
COPY index.html videos.js /usr/share/nginx/html/
EXPOSE 80
