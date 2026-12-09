<?php

declare(strict_types=1);

$root = getenv('APP_ROOT');
if (!is_string($root) || $root === '') {
    $root = dirname(__DIR__) . '/php';
}

require $root . '/bootstrap.php';
